from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    app_name: str = "RescueSync"
    bonita_base_url: str = "http://localhost:8080/bonita"
    bonita_username: str = "walter.bates"
    bonita_password: str = "bpm"
    bonita_process_name: str = "Gestion Integral de la Emergencia"
    bonita_process_version: str = "1.0"
    # Password compartida de los usuarios de prueba de la organización (ver entrega-2/ACME.xml).
    # bonita_username/password de arriba es el usuario técnico (walter.bates), para instanciar
    # y setear variables; estos son para completar tareas humanas (hay que ser miembro del actor).
    bonita_test_password: str = "bpm"
    # La primera llamada tras un rato sin uso tarda varios segundos (arranque en frío del motor).
    bonita_timeout_seconds: float = 10.0
    # API Nacional: la app NO la llama (solo Bonita). Estos valores los usan únicamente los scripts de verificación
    # de backend/scripts/, para revisar stock y reservas mientras corren los escenarios.
    nacional_base_url: str = "http://localhost:8002"
    nacional_timeout_seconds: float = 5.0
    # Cuenta de servicio con la que los scripts consultan la API Nacional (JWT).
    nacional_service_username: str = "app-service"
    nacional_service_password: str = "change-me-app"
    # Clave compartida con los conectores de Bonita (cabecera X-Api-Key en /api/bonita/*).
    bonita_api_key: str = "rescuesync-dev-key"
    database_url: str ="postgresql+psycopg://rescuesync:rescuesync@localhost:5432/rescuesync"
    session_secret: str = "dev-only-change-me"
    ventana_provisoria_horas: int = 72
    # Muestra los usuarios de demo y su contraseña en el login. Solo para desarrollo/demo.
    show_demo_users: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
