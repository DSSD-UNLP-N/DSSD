"""Alta de una ONG en Bonita (usuario + membresía) y en la app.

La app no llama a la API Nacional: la ONG se registra en el Sistema Nacional por su cuenta (POST /ongs) y su
inventario lo declara el operador nacional. Acá solo se guarda el CUIT, que es lo que Bonita le manda a la Nacional
al validar las ofertas. Lo local se crea al final y el usuario de Bonita se borra si eso falla.
"""
from __future__ import annotations

import re

import requests
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import hash_password
from app.integrations.bonita import BonitaClient, BonitaError, bonita_login
from app.models import Ong, Rol, Usuario
from app.schemas.api import AltaOngIn
from app.services import ServicioError

BONITA_GRUPO_ONG = "/rescuesync/ong"
BONITA_ROL_ONG = "representante_ong"

BONITA_CAIDO = "Bonita no responde; probá de nuevo en un momento."


class AltaOngError(ServicioError):
    status = 409


def normalizar_cuit(cuit: str) -> str:
    digitos = re.sub(r"\D", "", cuit)
    if len(digitos) != 11:
        raise AltaOngError("El CUIT debe tener 11 dígitos.", 422)
    return f"{digitos[:2]}-{digitos[2:10]}-{digitos[10]}"


def _borrar_usuario_bonita(bonita: BonitaClient, user_id: str) -> None:
    """Compensación: si falla, se ignora para que se informe el error original."""
    try:
        bonita.delete_user(user_id)
    except (BonitaError, requests.RequestException):
        pass


def _crear_en_bonita(settings: Settings, datos: AltaOngIn) -> tuple[BonitaClient, str]:
    user_id: str | None = None
    try:
        bonita = bonita_login(settings)
        if bonita.find_user_id(datos.username) is not None:
            raise AltaOngError("El usuario ya está registrado", 409)
        user_id = bonita.create_user(datos.username, settings.bonita_test_password, datos.nombre)
        bonita.add_membership(user_id, bonita.group_id(BONITA_GRUPO_ONG), bonita.role_id(BONITA_ROL_ONG))
    except (BonitaError, requests.RequestException) as exc:
        if user_id is not None:  # solo se crea después del login: `bonita` ya existe
            _borrar_usuario_bonita(bonita, user_id)
        raise AltaOngError(BONITA_CAIDO, 503) from exc
    return bonita, user_id


def alta_ong(db: Session, settings: Settings, datos: AltaOngIn) -> Usuario:
    cuit = normalizar_cuit(datos.cuit)

    existe = db.scalar(select(Ong.id).where(or_(Ong.nombre == datos.ong_nombre, Ong.cuit == cuit)))
    if existe is not None or db.scalar(select(Usuario.id).where(Usuario.username == datos.username)) is not None:
        raise AltaOngError("La ONG o el usuario ya está registrado", 409)

    bonita, user_id = _crear_en_bonita(settings, datos)

    try:
        ong = Ong(nombre=datos.ong_nombre, cuit=cuit)
        usuario = Usuario(username=datos.username, password_hash=hash_password(datos.password),
                          nombre=datos.nombre, rol=Rol.ONG, ong=ong)
        db.add(usuario)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        _borrar_usuario_bonita(bonita, user_id)
        raise AltaOngError("La ONG o el usuario ya está registrado", 409) from exc
    return usuario
