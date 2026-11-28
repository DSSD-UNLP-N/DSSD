"""Pauta de la cátedra: la app y la API Nacional no se comunican directamente, solo a través de Bonita."""
from pathlib import Path

APP = Path(__file__).resolve().parents[1] / "app"


def test_la_app_no_usa_la_url_ni_la_cuenta_de_la_api_nacional():
    usos = [str(p.relative_to(APP)) for p in APP.rglob("*.py")
            if p.name != "config.py" and "nacional_" in p.read_text(encoding="utf-8")]
    assert usos == []
