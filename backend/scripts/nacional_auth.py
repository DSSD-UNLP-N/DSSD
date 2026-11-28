"""Pedidos a la API Nacional con el JWT de la cuenta de servicio, para los escenarios que la consultan o la tocan directo.

La API exige token. Bonita entra con su cuenta de servicio; los escenarios entran con `app-service` (sale de NACIONAL_SERVICE_USERNAME / NACIONAL_SERVICE_PASSWORD) y, si Nacional
contesta 401 porque el token venció, vuelven a entrar una sola vez.

    from nacional_auth import nacional_get, nacional_post
    ficha = nacional_get(f"{nacional}/ongs/{cuit}", timeout=60).json()
"""
from __future__ import annotations

import requests

_TOKEN: str | None = None  # un login por proceso; se renueva si Nacional contesta 401


def _cabeceras(renovar: bool = False) -> dict[str, str]:
    from app.core.config import get_settings

    global _TOKEN
    cfg = get_settings()
    if renovar or _TOKEN is None:
        r = requests.post(f"{cfg.nacional_base_url.rstrip('/')}/login", timeout=60,
                          json={"username": cfg.nacional_service_username, "password": cfg.nacional_service_password})
        r.raise_for_status()
        _TOKEN = r.json()["access_token"]
    return {"Authorization": f"Bearer {_TOKEN}"}


def nacional_pedir(metodo: str, url: str, **kwargs) -> requests.Response:
    headers = dict(kwargs.pop("headers", {}))
    for renovar in (False, True):
        respuesta = requests.request(metodo, url, headers={**_cabeceras(renovar), **headers}, **kwargs)
        if respuesta.status_code != 401:
            break
    return respuesta


def nacional_get(url: str, **kwargs) -> requests.Response:
    return nacional_pedir("GET", url, **kwargs)


def nacional_post(url: str, **kwargs) -> requests.Response:
    return nacional_pedir("POST", url, **kwargs)
