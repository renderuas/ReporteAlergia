import jinja2

EMAIL_TEMPLATE = """<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Informe de Alergia - {{ locality }}</title>
    <style>
        /* Estilos generales para clientes de correo modernos */
        body {
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif;
            background-color: #f8fafc;
            color: #334155;
            margin: 0;
            padding: 0;
            -webkit-font-smoothing: antialiased;
        }
        .container {
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
        }
        .header {
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            color: #ffffff;
            padding: 30px 24px;
            border-radius: 16px 16px 0 0;
            text-align: center;
        }
        .header h1 {
            margin: 0 0 8px 0;
            font-size: 24px;
            font-weight: 700;
            letter-spacing: -0.5px;
        }
        .header p {
            margin: 0;
            font-size: 14px;
            color: #94a3b8;
        }
        .card {
            background-color: #ffffff;
            border-radius: 16px;
            padding: 24px;
            margin-top: 16px;
            border: 1px solid #e2e8f0;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        }
        .summary-card {
            text-align: center;
            border-left: 6px solid {{ overall_color }};
        }
        .badge {
            display: inline-block;
            padding: 6px 16px;
            font-size: 14px;
            font-weight: 700;
            border-radius: 9999px;
            color: #ffffff;
            margin-bottom: 12px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        .badge-alto { background-color: #ef4444; }
        .badge-medio { background-color: #f59e0b; }
        .badge-bajo { background-color: #10b981; }
        
        .pollen-list {
            margin-top: 16px;
        }
        .pollen-item {
            padding: 12px 0;
            border-bottom: 1px solid #f1f5f9;
        }
        .pollen-item:last-child {
            border-bottom: none;
        }
        .pollen-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 6px;
        }
        .pollen-name {
            font-weight: 600;
            font-size: 15px;
            color: #1e293b;
        }
        .pollen-value {
            font-size: 14px;
            color: #64748b;
        }
        .pollen-level-label {
            font-size: 12px;
            font-weight: 700;
            padding: 2px 8px;
            border-radius: 4px;
            text-transform: uppercase;
        }
        .level-alto { color: #ef4444; background-color: #fee2e2; }
        .level-medio { color: #d97706; background-color: #fef3c7; }
        .level-bajo { color: #059669; background-color: #d1fae5; }
        
        .progress-bar-container {
            height: 6px;
            background-color: #e2e8f0;
            border-radius: 9999px;
            overflow: hidden;
            width: 100%;
        }
        .progress-bar {
            height: 100%;
            border-radius: 9999px;
        }
        
        .section-title {
            font-size: 16px;
            font-weight: 700;
            color: #0f172a;
            margin: 0 0 16px 0;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            border-bottom: 2px solid #e2e8f0;
            padding-bottom: 8px;
        }
        
        .recommendation-list {
            padding-left: 20px;
            margin: 0;
        }
        .recommendation-item {
            margin-bottom: 10px;
            font-size: 14px;
            line-height: 1.5;
            color: #475569;
        }
        
        .footer {
            text-align: center;
            padding: 24px;
            font-size: 12px;
            color: #94a3b8;
            line-height: 1.5;
        }
        .footer a {
            color: #64748b;
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- CABECERA -->
        <div class="header">
            <h1>Estado Alergológico</h1>
            <p>Municipio: <strong>{{ locality }}</strong> &nbsp;|&nbsp; Captador de Referencia: <strong>{{ station_name }}</strong></p>
            <p style="margin-top: 4px; font-size: 12px;">Fecha de Medición: {{ date }}</p>
        </div>

        <!-- RESUMEN EJECUTIVO -->
        <div class="card summary-card">
            <span class="badge badge-{{ overall_risk | lower }}">{{ overall_risk }} Riesgo</span>
            <h2 style="margin: 0 0 8px 0; font-size: 20px; color: #0f172a;">
                {% if overall_risk == 'Alto' %}
                    Alerta por Niveles Altos de Polen
                {% elif overall_risk == 'Medio' %}
                    Niveles Moderados de Polen Activos
                {% else %}
                    Niveles de Polen Bajos y Estables
                {% endif %}
            </h2>
            <p style="margin: 0; font-size: 14px; line-height: 1.6; color: #475569;">
                {% if overall_risk == 'Alto' %}
                    Se registran niveles de concentración elevados en la atmósfera para uno o más tipos de pólenes. Se recomienda a las personas propensas a alergias tomar precauciones extremas en exteriores y tener a mano su medicación habitual.
                {% elif overall_risk == 'Medio' %}
                    Se observan concentraciones moderadas de polen. Las personas alérgicas más sensibles podrían experimentar síntomas leves o moderados. Se aconseja un seguimiento preventivo.
                {% else %}
                    Los niveles de polen en el captador de referencia están en rangos de baja concentración para todas las especies analizadas. El riesgo de sufrir síntomas alergénicos agudos es muy bajo hoy.
                {% endif %}
            </p>
            
            {% if active_pollens %}
                <div style="margin-top: 16px; padding: 12px; background-color: #f8fafc; border-radius: 8px; text-align: left; border: 1px dashed #cbd5e1;">
                    <strong style="font-size: 13px; color: #334155; text-transform: uppercase;">Alérgenos Activos hoy:</strong>
                    <div style="margin-top: 6px; font-size: 13px; color: #475569;">
                        {% for p in active_pollens %}
                            • <strong style="color: #1e293b;">{{ p.type }}</strong>: {{ p.concentration }} granos/m³ (<span style="color: {{ p.color }}; font-weight: bold;">{{ p.risk }}</span>){% if not loop.last %}<br>{% endif %}
                        {% endfor %}
                    </div>
                </div>
            {% endif %}
        </div>
        
        <!-- GRÁFICO HISTÓRICO -->
        {% if chart_url %}
        <div class="card" style="text-align: center;">
            <h3 class="section-title">Evolución Temporal</h3>
            <img src="{{ chart_url }}" alt="Gráfico de Evolución de Polen" style="max-width: 100%; height: auto; border-radius: 8px; border: 1px solid #e2e8f0;">
        </div>
        {% endif %}

        <!-- DETALLE PORMENORIZADO -->
        <div class="card">
            <h3 class="section-title">Informe Pormenorizado</h3>
            <div class="pollen-list">
                {% for p in pollens %}
                    <div class="pollen-item">
                        <div class="pollen-header">
                            <div>
                                <span class="pollen-name">{{ p.type }}</span>
                                <span style="margin-left: 8px;" class="pollen-level-label level-{{ p.risk | lower }}">{{ p.risk }}</span>
                            </div>
                            <span class="pollen-value"><strong>{{ p.concentration }}</strong> gr/m³</span>
                        </div>
                        <div class="progress-bar-container">
                            {# Calcular anchura de barra progresiva, maxeada a 100% para visualización. #}
                            {% set pct = (p.concentration / 300 * 100) | round | int %}
                            {% if pct > 100 %}{% set pct = 100 %}{% endif %}
                            {% if pct < 5 %}{% set pct = 5 %}{% endif %}
                            <div class="progress-bar" style="width: {{ pct }}%; background-color: {{ p.color }};"></div>
                        </div>
                    </div>
                {% endfor %}
            </div>
        </div>

        <!-- RECOMENDACIONES DE SALUD -->
        <div class="card">
            <h3 class="section-title">Recomendaciones de Salud</h3>
            <ul class="recommendation-list">
                {% if overall_risk == 'Alto' or overall_risk == 'Medio' %}
                    <li class="recommendation-item"><strong>Evita actividades al aire libre:</strong> Especialmente durante el amanecer y el atardecer, cuando las concentraciones de polen suelen ser mayores en el aire.</li>
                    <li class="recommendation-item"><strong>Ventilación del hogar:</strong> Ventila la casa únicamente durante 5 o 10 minutos a mediodía, y mantén las ventanas cerradas el resto del tiempo.</li>
                    <li class="recommendation-item"><strong>Protección ocular y facial:</strong> Usa gafas de sol en la calle y mascarilla quirúrgica si el polen al que tienes alergia está en niveles muy altos.</li>
                    <li class="recommendation-item"><strong>Higiene personal:</strong> Dúchate y lávate el pelo al llegar a casa de la calle para eliminar los granos de polen adheridos a la piel y el cabello.</li>
                    <li class="recommendation-item"><strong>Filtros de coche:</strong> Asegúrate de que los filtros de polen del aire acondicionado de tu coche estén limpios y viaja con las ventanillas cerradas.</li>
                {% else %}
                    <li class="recommendation-item">Las condiciones ambientales son favorables. Las personas alérgicas habituales pueden realizar actividades al aire libre de forma segura.</li>
                    <li class="recommendation-item">Como medida de mantenimiento preventivo general, mantén limpio el sistema de climatización de tu vivienda y coche.</li>
                {% endif %}
                <li class="recommendation-item"><strong>Seguimiento médico:</strong> Sigue estrictamente la pauta de antihistamínicos o inhaladores prescrita por tu alergólogo, incluso en días de riesgo moderado o bajo.</li>
            </ul>
        </div>

        <!-- FOOTER -->
        <div class="footer">
            <p>Este informe ha sido generado automáticamente de forma personalizada para {{ locality }}.</p>
            <p>Datos oficiales obtenidos en tiempo real de la <strong>Red Palinológica de la Comunidad de Madrid (Red Palinocam)</strong> a través del Portal de Datos Abiertos.</p>
            <p>Para más información y boletines de predicción oficial a 72 horas, visita la web oficial de <a href="https://www.comunidad.madrid/servicios/salud/polen">Polen de la Comunidad de Madrid</a>.</p>
        </div>
    </div>
</body>
</html>
"""

class ReportBuilder:
    def __init__(self):
        # Configurar Jinja2
        self.template = jinja2.Template(EMAIL_TEMPLATE)

    def generate_html_report(self, processed_data: dict) -> str:
        """Renderiza la plantilla HTML usando los datos procesados."""
        return self.template.render(**processed_data)
