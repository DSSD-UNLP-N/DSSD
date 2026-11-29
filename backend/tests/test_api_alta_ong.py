import responses

from tests.conftest import body_alta_ong, mock_bonita_alta_ong

URL = "/api/ongs/alta"


@responses.activate
def test_alta_sin_sesion_201(client, seeded):
    mock_bonita_alta_ong()
    r = client.post(URL, json=body_alta_ong())
    assert r.status_code == 201
    assert r.json()["cuit"] == "30-71234567-8"
    login = client.post("/api/auth/login", json={"username": "ong.techo", "password": "secreto123"})
    assert login.status_code == 200
    assert login.json()["rol"] == "ONG"


@responses.activate
def test_alta_recorta_espacios(client, seeded):
    mock_bonita_alta_ong()
    r = client.post(URL, json=body_alta_ong(username="  ong.caritas "))
    assert r.status_code == 201
    assert r.json()["username"] == "ong.caritas"


def test_alta_duplicado_409_detail_en_espanol(client, seeded):
    r = client.post(URL, json=body_alta_ong(username="ong.cruzroja"))
    assert r.status_code == 409
    assert "ya está registrado" in r.json()["detail"]


def test_ya_no_hay_catalogo_publico_ni_inventario(client, seeded, login):
    """La app dejó de leer y declarar en la API Nacional: esas rutas no existen más."""
    assert client.get(f"{URL}/tipos-recurso").status_code in (404, 405)
    login("ong.cruzroja")
    assert client.get("/api/ong/inventario").status_code == 404


def test_alta_username_con_caracteres_que_la_api_nacional_rechaza_422(client, seeded):
    for username in ("ana paz", "ana@mail", "ñandú"):
        assert client.post(URL, json=body_alta_ong(username=username)).status_code == 422, username
