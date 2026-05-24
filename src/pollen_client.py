import requests
import os
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# URL por defecto en caso de fallo de la API CKAN
FALLBACK_CSV_URL = "https://datos.comunidad.madrid/dataset/e608aace-3593-43a3-8c91-02332137fa83/resource/1f2c4851-b69b-4daa-85ae-89f56cabc67d/download/mediciones_polen.csv"
DATASET_ID = "e608aace-3593-43a3-8c91-02332137fa83"  # ID para 'mediciones_polen' (Niveles de polen por tipo polínico)

class PollenClient:
    def __init__(self, cache_dir=None):
        if cache_dir is None:
            self.cache_dir = Path(__file__).resolve().parent.parent / "data_cache"
        else:
            self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)

    def fetch_csv_url_from_api(self):
        """Busca el recurso CSV en la API CKAN de la Comunidad de Madrid."""
        api_url = f"https://datos.comunidad.madrid/api/3/action/package_show?id={DATASET_ID}"
        try:
            logger.info("Consultando la API CKAN para encontrar el CSV más reciente...")
            response = requests.get(api_url, timeout=15)
            response.raise_for_status()
            data = response.json()
            
            if data.get("success"):
                resources = data.get("result", {}).get("resources", [])
                for resource in resources:
                    if resource.get("format", "").upper() == "CSV":
                        url = resource.get("url")
                        if url:
                            logger.info(f"URL de CSV encontrada vía API: {url}")
                            return url
            else:
                logger.warning("La API respondió success=False")
        except Exception as e:
            logger.error(f"Error consultando la API CKAN: {e}")
            
        logger.info(f"Usando URL de fallback para la descarga: {FALLBACK_CSV_URL}")
        return FALLBACK_CSV_URL

    def download_latest_pollen_data(self) -> Path:
        """Descarga el CSV actual y lo guarda en el caché local. Devuelve la ruta al archivo."""
        csv_url = self.fetch_csv_url_from_api()
        target_path = self.cache_dir / "mediciones_polen.csv"
        
        try:
            logger.info(f"Descargando datos de polen desde: {csv_url} ...")
            response = requests.get(csv_url, timeout=20)
            response.raise_for_status()
            
            with open(target_path, "wb") as f:
                f.write(response.content)
            logger.info(f"Datos descargados con éxito en: {target_path} ({len(response.content)} bytes)")
            return target_path
        except Exception as e:
            # Si falla la descarga y tenemos una copia local en cache, podemos intentar reutilizarla
            if target_path.exists():
                logger.warning(f"Error al descargar datos: {e}. Reutilizando archivo en caché local en {target_path}")
                return target_path
            else:
                logger.error(f"No se pudieron descargar los datos de polen y no hay caché local: {e}")
                raise Exception(f"No se pudieron descargar los datos de polen y no hay caché local: {e}")
