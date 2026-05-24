import csv
import logging
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

class PollenParser:
    def __init__(self, config):
        self.config = config
        self.thresholds = config.get("thresholds", {})
        self.default_thresholds = config.get("default_thresholds", {"medium": 30, "high": 100})
        self.station_code = config.get("station_code")
        self.station_name = config.get("station_name")

    def parse_date(self, date_str):
        """Parsea la fecha del CSV soportando formatos con guiones o barras."""
        if not date_str:
            return None
        # Limpiar la fecha de horas o milisegundos
        clean_date = date_str.split()[0].strip()
        # Normalizar separadores
        clean_date = clean_date.replace('/', '-')
        
        for fmt in ("%Y-%m-%d", "%d-%m-%Y"):
            try:
                return datetime.strptime(clean_date, fmt).date()
            except ValueError:
                continue
        return None

    def read_csv(self, file_path: Path):
        """Lee el archivo CSV e intenta decodificarlo de forma robusta."""
        # Intentar UTF-8-sig (para manejar el BOM) y luego Latin-1 como fallback
        encodings = ['utf-8-sig', 'latin-1', 'cp1252']
        content = None
        
        for encoding in encodings:
            try:
                with open(file_path, "r", encoding=encoding) as f:
                    content = f.read()
                # Si se leyó con éxito, verificar que no esté vacío
                if content:
                    logger.info(f"Archivo CSV cargado con éxito usando codificación: {encoding}")
                    break
            except (UnicodeDecodeError, Exception) as e:
                logger.debug(f"Fallo al intentar abrir con {encoding}: {e}")
                continue
                
        if not content:
            raise Exception("No se pudo leer el archivo CSV con ninguna de las codificaciones habituales.")
            
        lines = content.splitlines()
        if not lines:
            raise Exception("El archivo CSV está vacío.")
            
        delim = ';' if ';' in lines[0] else ','
        reader = csv.DictReader(lines, delimiter=delim)
        
        # Normalizar los nombres de las columnas para evitar espacios o BOM residuales
        fieldnames = reader.fieldnames
        if fieldnames:
            normalized_fields = []
            for name in fieldnames:
                clean_name = name.replace('\ufeff', '').strip()
                normalized_fields.append(clean_name)
            reader.fieldnames = normalized_fields
            
        return list(reader)

    def determine_risk(self, pollen_type, concentration):
        """Determina el nivel de riesgo (Bajo, Medio, Alto) y su color asociado."""
        # Buscar en thresholds normales y normalizar nombres de tipos de polen
        p_key = pollen_type.strip()
        
        # Encontrar umbral (con coincidencias parciales si es necesario)
        threshold = None
        for key in self.thresholds:
            if key.lower() in p_key.lower() or p_key.lower() in key.lower():
                threshold = self.thresholds[key]
                break
                
        if not threshold:
            threshold = self.default_thresholds
            
        medium = threshold.get("medium", 30)
        high = threshold.get("high", 100)
        
        if concentration < medium:
            return "Bajo", "green", "#2ecc71"
        elif concentration < high:
            return "Medio", "orange", "#f39c12"
        else:
            return "Alto", "red", "#e74c3c"

    def generate_history_chart(self, station_rows, top_pollen_types, last_n_days=7):
        """Genera la URL del gráfico de QuickChart para los pólenes más activos en los últimos N días."""
        import json
        import urllib.parse
        
        # 1. Obtener todas las lecturas agrupadas por fecha y tipo polínico
        daily_data = {} # {date: {pollen_type: concentration}}
        
        for row in station_rows:
            d = self.parse_date(row.get("fecha_lectura"))
            if not d:
                continue
            
            p_type = row.get("tipo_polinico", "").strip()
            try:
                conc = int(row.get("granos_de_polen_x_metro_cubico", 0))
            except ValueError:
                conc = 0
                
            if d not in daily_data:
                daily_data[d] = {}
            daily_data[d][p_type] = conc
            
        # 2. Obtener las últimas N fechas ordenadas
        sorted_dates = sorted(list(daily_data.keys()))
        last_dates = sorted_dates[-last_n_days:] if len(sorted_dates) > last_n_days else sorted_dates
        
        if not last_dates:
            return None
            
        # 3. Preparar las etiquetas (X-Axis) y los datasets (Y-Axis)
        labels = [d.strftime("%d/%m") for d in last_dates]
        
        # Colores modernos para el gráfico
        chart_colors = ["#ef4444", "#f59e0b", "#3b82f6", "#8b5cf6", "#06b6d4"]
        
        datasets = []
        for idx, p_type in enumerate(top_pollen_types):
            color = chart_colors[idx % len(chart_colors)]
            data_points = []
            for d in last_dates:
                data_points.append(daily_data[d].get(p_type, 0))
                
            datasets.append({
                "label": p_type,
                "data": data_points,
                "borderColor": color,
                "backgroundColor": color,
                "fill": False,
                "lineTension": 0.2,
                "borderWidth": 3,
                "pointRadius": 4
            })
            
        # 4. Construir la configuración del gráfico para QuickChart (Chart.js v2)
        chart_config = {
            "type": "line",
            "data": {
                "labels": labels,
                "datasets": datasets
            },
            "options": {
                "title": {
                    "display": True,
                    "text": f"Evolución últimos {len(last_dates)} registros (granos/m³)",
                    "fontSize": 13,
                    "fontColor": "#1e293b"
                },
                "legend": {
                    "position": "bottom",
                    "labels": {
                        "boxWidth": 10,
                        "fontSize": 10,
                        "fontColor": "#475569"
                    }
                },
                "scales": {
                    "xAxes": [{
                        "gridLines": {
                            "color": "#f1f5f9"
                        },
                        "ticks": {
                            "fontColor": "#64748b",
                            "fontSize": 9
                        }
                    }],
                    "yAxes": [{
                        "gridLines": {
                            "color": "#f1f5f9"
                        },
                        "ticks": {
                            "beginAtZero": True,
                            "fontColor": "#64748b",
                            "fontSize": 9
                        }
                    }]
                }
            }
        }
        
        # 5. Codificar en URL
        json_str = json.dumps(chart_config)
        encoded_json = urllib.parse.quote(json_str)
        return f"https://quickchart.io/chart?c={encoded_json}"

    def process_data(self, file_path: Path):
        """Procesa el CSV para el captador configurado y extrae la fecha más reciente y niveles de riesgo."""
        rows = self.read_csv(file_path)
        
        # Filtrar filas para el captador seleccionado
        station_rows = []
        for row in rows:
            if row.get("captador") == self.station_code:
                station_rows.append(row)
                
        if not station_rows:
            # Si no hay datos específicos de la estación, listar las estaciones disponibles en el CSV
            available_stations = sorted(list(set(row.get("captador") for row in rows if row.get("captador"))))
            raise Exception(f"No se encontraron datos para el captador '{self.station_code}' en el CSV. "
                            f"Captadores disponibles en el archivo: {available_stations}")
            
        # Determinar la fecha más reciente para esta estación
        dates_in_station = []
        for row in station_rows:
            d = self.parse_date(row.get("fecha_lectura"))
            if d:
                dates_in_station.append((d, row.get("fecha_lectura")))
                
        if not dates_in_station:
            raise Exception(f"No se encontraron fechas válidas para la estación {self.station_code}")
            
        # Obtener el registro más reciente por fecha
        max_parsed_date, max_date_str = max(dates_in_station, key=lambda x: x[0])
        logger.info(f"Fecha de medición más reciente para {self.station_name} ({self.station_code}): {max_parsed_date}")
        
        # Filtrar mediciones para la fecha más reciente
        latest_measurements = []
        for row in station_rows:
            if row.get("fecha_lectura") == max_date_str:
                latest_measurements.append(row)
                
        processed_pollens = []
        overall_risk_level = "Bajo"
        overall_color = "#2ecc71" # Verde
        
        for item in latest_measurements:
            p_type = item.get("tipo_polinico", "Desconocido")
            try:
                conc = int(item.get("granos_de_polen_x_metro_cubico", 0))
            except ValueError:
                conc = 0
                
            risk, label, color = self.determine_risk(p_type, conc)
            
            # Actualizar riesgo global (Alto sobreescribe Medio, Medio sobreescribe Bajo)
            if risk == "Alto":
                overall_risk_level = "Alto"
                overall_color = "#e74c3c"
            elif risk == "Medio" and overall_risk_level != "Alto":
                overall_risk_level = "Medio"
                overall_color = "#f39c12"
                
            processed_pollens.append({
                "type": p_type,
                "concentration": conc,
                "risk": risk,
                "label": label,
                "color": color
            })
            
        # Ordenar pólenes por concentración descendente
        processed_pollens.sort(key=lambda x: x["concentration"], reverse=True)
        
        # Crear un resumen de los pólenes más activos (con riesgo Medio o Alto)
        active_pollens = [p for p in processed_pollens if p["risk"] in ("Medio", "Alto")]
        
        # Obtener los 3 pólenes con mayor presencia hoy para graficar su histórico
        top_types_to_chart = [p["type"] for p in processed_pollens[:3] if p["concentration"] > 0]
        if not top_types_to_chart and processed_pollens:
            top_types_to_chart = [processed_pollens[0]["type"]]
            
        chart_url = self.generate_history_chart(station_rows, top_types_to_chart, last_n_days=7)
        
        return {
            "date": max_parsed_date.strftime("%d/%m/%Y"),
            "locality": self.config.get("selected_locality"),
            "station_code": self.station_code,
            "station_name": self.station_name,
            "overall_risk": overall_risk_level,
            "overall_color": overall_color,
            "pollens": processed_pollens,
            "active_pollens": active_pollens,
            "chart_url": chart_url
        }
