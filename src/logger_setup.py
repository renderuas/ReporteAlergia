import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / "logs"
LOG_FILE = LOG_DIR / "pollen_report.log"

def setup_logger():
    """Configura el sistema de logs escribiendo a consola y a un archivo rotativo."""
    # Crear carpeta de logs si no existe
    LOG_DIR.mkdir(exist_ok=True)
    
    # Obtener el logger raíz
    root_logger = logging.getLogger()
    
    # Evitar duplicar manejadores si ya está configurado
    if root_logger.handlers:
        return
        
    root_logger.setLevel(logging.INFO)
    
    # Formato de los logs
    formatter = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] (%(name)s) %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # Manejador para archivo rotativo (máx 1MB, mantiene 3 copias de seguridad)
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=1024 * 1024,
        backupCount=3,
        encoding="utf-8"
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    
    # Manejador para la consola
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    
    # Añadir manejadores al logger raíz
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    
    logging.info("Sistema de logs inicializado con éxito. Archivo de log en: %s", LOG_FILE)
