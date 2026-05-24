import argparse
import sys
import logging
from pathlib import Path

# Añadir directorio actual al path por si se ejecuta directamente
sys.path.append(str(Path(__file__).resolve().parent))

from src.logger_setup import setup_logger
from src.config_loader import load_app_config, ConfigError
from src.pollen_client import PollenClient
from src.data_parser import PollenParser
from src.report_builder import ReportBuilder
from src.email_sender import EmailSender

logger = logging.getLogger("main")

def main():
    setup_logger()
    parser = argparse.ArgumentParser(description="Boletín de Alergia de Madrid - Generador y Envío")
    parser.add_argument("--dry-run", action="store_true", help="Genera el informe HTML localmente pero no envía el email.")
    parser.add_argument("--locality", type=str, help="Sobrescribe la localidad a reportar (ej: 'Coslada', 'Rivas Vaciamadrid').")
    parser.add_argument("--csv", type=str, help="Usa un archivo CSV local en lugar de descargar de la API oficial.")
    
    args = parser.parse_args()

    try:
        # 1. Cargar configuración básica
        config = load_app_config()
        
        # Sobrescribir localidad si se pasa por argumento
        if args.locality:
            config["selected_locality"] = args.locality
            # Re-resolver mapeo de estación
            config_json_path = Path(__file__).resolve().parent / "config.json"
            if config_json_path.exists():
                import json
                with open(config_json_path, "r", encoding="utf-8") as f:
                    meta_cfg = json.load(f)
                mappings = meta_cfg.get("locality_mappings", {})
                loc_key = args.locality.lower().strip()
                code = mappings.get(loc_key)
                if not code:
                    for key, c_code in mappings.items():
                        if key in loc_key or loc_key in key:
                            code = c_code
                            break
                if code:
                    config["station_code"] = code
                    config["station_name"] = meta_cfg.get("station_names", {}).get(code, code)
                    logger.info(f"Sobrescribiendo localidad: {args.locality} (mapeado a captador: {config['station_name']} [{code}])")
                else:
                    config["station_code"] = "COSL"
                    config["station_name"] = meta_cfg.get("station_names", {}).get("COSL", "Coslada")
                    logger.info(f"Sobrescribiendo localidad: {args.locality} (no mapeado, captador por defecto: Coslada [COSL])")

        logger.info(f"Iniciando reporte para la localidad: '{config['selected_locality']}'")
        logger.info(f"Estación de referencia: {config['station_name']} ({config['station_code']})")

        # 2. Obtener archivo de datos
        if args.csv:
            csv_path = Path(args.csv)
            if not csv_path.exists():
                logger.error(f"El archivo CSV local especificado no existe: {csv_path}")
                sys.exit(1)
            logger.info(f"Usando archivo CSV local: {csv_path}")
        else:
            client = PollenClient()
            csv_path = client.download_latest_pollen_data()

        # 3. Procesar datos
        parser_pollen = PollenParser(config)
        processed_data = parser_pollen.process_data(csv_path)

        # 4. Generar reporte HTML
        builder = ReportBuilder()
        html_content = builder.generate_html_report(processed_data)

        # 5. Guardar copia local del reporte
        reports_dir = Path(__file__).resolve().parent / "reports"
        reports_dir.mkdir(exist_ok=True)
        report_file = reports_dir / "last_report.html"
        
        with open(report_file, "w", encoding="utf-8") as f:
            f.write(html_content)
        logger.info(f"Copia del reporte guardada localmente en: {report_file}")

        # 6. Envío del email
        if args.dry_run:
            logger.info("--- MODO DRY-RUN ACTIVADO ---")
            logger.info("El informe HTML se ha generado correctamente.")
            logger.info(f"Riesgo global calculado: {processed_data['overall_risk']}")
            logger.info(f"Pólenes activos: %s", [p['type'] + ': ' + str(p['concentration']) + ' gr/m3' for p in processed_data['active_pollens']])
            logger.info("El envío de correo se ha omitido de acuerdo con el parámetro --dry-run.")
            logger.info("------------------------------")
        else:
            sender = EmailSender(config)
            success = sender.send_report(
                html_content=html_content,
                locality=processed_data["locality"],
                overall_risk=processed_data["overall_risk"],
                date_str=processed_data["date"]
            )
            if success:
                logger.info("Proceso completado con éxito. Correo enviado.")
            else:
                logger.error("El proceso de análisis finalizó correctamente, pero falló el envío del correo.")
                sys.exit(1)

    except ConfigError as ce:
        logger.error(f"Error de Configuración: {ce}")
        sys.exit(1)
    except Exception as e:
        logger.exception("Error inesperado durante la ejecución: %s", e)
        sys.exit(1)

if __name__ == "__main__":
    main()
