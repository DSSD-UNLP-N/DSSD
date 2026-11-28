import json

import pytest
import responses

from app.core.config import get_settings
from app.core.security import verify_password
from app.models import Ong, Rol
from app.schemas.api import AltaOngIn
from app.services.alta_ong import AltaOngError, alta_ong, normalizar_cuit
from tests.conftest import mock_bonita_alta_ong, mock_login

def _datos(**kw) -> AltaOngIn:
    base = dict(ong_nombre="Techo Digno", cuit="30-71234567-8", nombre="Ana Paz", username="ong.techo",
                password="secreto123")
    base.update(kw)
    return AltaOngIn(**base)


def _llamadas(metodo, sufijo):
    return [c for c in responses.calls if c.request.method == metodo and c.request.url.split("?")[0].endswith(sufijo)]


def _ongs(factory):
    with factory() as s:
        return [o.cuit for o in s.query(Ong).all()]


@responses.activate
def test_alta_ok_crea_en_bonita_y_en_la_app_sin_llamar_a_la_nacional(seeded):
    mock_bonita_alta_ong()
    with seeded() as s:
        u = alta_ong(s, get_settings(), _datos())
        assert u.rol == Rol.ONG
        assert u.ong.cuit == "30-71234567-8"
        assert verify_password("secreto123", u.password_hash)
    assert all("nacional" not in c.request.url for c in responses.calls)  # solo Bonita habla con la Nacional
    assert json.loads(_llamadas("POST", "/API/identity/user")[0].request.body)["password"] == "bpm"
    assert json.loads(_llamadas("POST", "/API/identity/membership")[0].request.body) == {
        "user_id": "77", "group_id": "5", "role_id": "3"}
    assert "30-71234567-8" in _ongs(seeded)


@responses.activate
def test_duplicado_local_no_llama_a_nadie(seeded):
    with seeded() as s:
        with pytest.raises(AltaOngError) as e:
            alta_ong(s, get_settings(), _datos(username="ong.cruzroja"))
    assert e.value.status == 409
    assert len(responses.calls) == 0


@responses.activate
def test_cuit_sin_guiones_se_normaliza_y_detecta_duplicado(seeded):
    with seeded() as s:
        with pytest.raises(AltaOngError) as e:
            alta_ong(s, get_settings(), _datos(cuit="30546665445"))
    assert e.value.status == 409
    assert normalizar_cuit("30712345678") == "30-71234567-8"
    with pytest.raises(AltaOngError) as e2:
        normalizar_cuit("123")
    assert e2.value.status == 422


@responses.activate
def test_usuario_ya_existe_en_bonita(seeded):
    mock_bonita_alta_ong(usuario_existente=[{"id": "9"}])
    with seeded() as s:
        with pytest.raises(AltaOngError) as e:
            alta_ong(s, get_settings(), _datos())
    assert e.value.status == 409
    assert _llamadas("POST", "/API/identity/user") == []


@responses.activate
def test_bonita_login_falla_no_crea_nada(seeded):
    mock_login(status=401)
    with seeded() as s:
        with pytest.raises(AltaOngError) as e:
            alta_ong(s, get_settings(), _datos())
    assert e.value.status == 503
    assert "30-71234567-8" not in _ongs(seeded)
