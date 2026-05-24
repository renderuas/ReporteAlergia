import os
import json
import logging
from pathlib import Path
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Cargar variables de entorno de .env
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

class ConfigError(Exception):
    pass

def load_app_config():
    """Carga config.json y las variables de entorno, validando los valores requeridos."""
    config_path = BASE_DIR / "config.json"
    if not config_path.exists():
        raise ConfigError(f"No se encuentra el archivo de configuración en {config_path}")
        
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
    except Exception as e:
        raise ConfigError(f"Error al leer config.json: {e}")

    # Cargar variables de entorno
    smtp_host = os.getenv("SMTP_HOST")
    smtp_port_raw = os.getenv("SMTP_PORT")
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")
    email_sender = os.getenv("EMAIL_SENDER")
    recipients_raw = os.getenv("RECIPIENTS")
    selected_locality = os.getenv("SELECTED_LOCALITY", "Rivas Vaciamadrid")

    # Validaciones básicas (solo para ejecución normal, se puede saltar en dry-run si no se envían correos)
    recipients = []
    if recipients_raw:
        recipients = [r.strip() for r in recipients_raw.split(",") if r.strip()]

    smtp_port = 587
    if smtp_port_raw:
        try:
            smtp_port = int(smtp_port_raw)
        except ValueError:
            pass

    # Obtener mapeo de localidad a captador
    mappings = config.get("locality_mappings", {})
    locality_key = selected_locality.lower().strip()
    
    # Buscar el captador para la localidad
    station_code = mappings.get(locality_key)
    if not station_code:
        # Intento de búsqueda parcial
        for key, code in mappings.items():
            if key in locality_key or locality_key in key:
                station_code = code
                break
                
    if not station_code:
        # Fallback por defecto a Coslada si no se encuentra
        station_code = "COSL"
        logger.warning(f"No se encontró mapeo para '{selected_locality}'. Se usará el captador por defecto COSL (Coslada).")

    station_name = config.get("station_names", {}).get(station_code, station_code)

    return {
        "smtp_host": smtp_host,
        "smtp_port": smtp_port,
        "smtp_user": smtp_user,
        "smtp_password": smtp_password,
        "email_sender": email_sender,
        "recipients": recipients,
        "selected_locality": selected_locality,
        "station_code": station_code,
        "station_name": station_name,
        "thresholds": config.get("thresholds", {}),
        "default_thresholds": config.get("default_thresholds", {"medium": 30, "high": 100})
    }
