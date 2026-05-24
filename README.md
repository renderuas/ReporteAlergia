# Alerta Polen: Generador y Envío de Informes de Alergia (Comunidad de Madrid)

Este proyecto es una aplicación de Python diseñada para descargar de forma automática las mediciones diarias de niveles de polen en la Comunidad de Madrid, filtrar los datos para una localidad específica (mapeándola a su estación de referencia si no tiene captador propio), generar un boletín HTML responsivo de aspecto profesional y enviarlo por correo electrónico a una lista de destinatarios configurada.

---

## Características principales

- **Acceso a datos oficiales:** Conexión programática con la API CKAN de Datos Abiertos de la Comunidad de Madrid para descargar el CSV diario en tiempo real.
- **Mapeo de localidades:** Diccionario de equivalencias dinámico (por ejemplo, asocia automáticamente **Rivas Vaciamadrid** a la estación de **Coslada**, que es la más cercana).
- **Formato HTML prémium:** Generación de un reporte responsivo (compatible con la mayoría de clientes de correo, como Gmail u Outlook) con:
  - **Resumen ejecutivo:** Estado general de alerta con indicador de color de riesgo global.
  - **Gráfico de evolución:** Línea de evolución temporal con el histórico de los últimos 7 registros para los 3 alérgenos más activos (gracias a QuickChart.io, renderizable directamente en el email sin JavaScript).
  - **Informe pormenorizado:** Lista detallada de alérgenos ordenados por concentración, con barras de progreso de color según el nivel de alerta (Bajo/Medio/Alto).
  - **Recomendaciones de salud:** Consejos preventivos dinámicos adaptados al nivel de riesgo activo.
- **Logs del sistema:** Historial detallado de operaciones y errores de red o SMTP guardado localmente en un archivo rotativo para evitar saturar el disco (`logs/pollen_report.log`).
- **Modo Dry-Run:** Opción para probar la descarga de datos y ver la salida del análisis localmente en HTML sin realizar envíos de correo.

---

## Estructura del proyecto

```text
InfomeAlergia/
│
├── .env                  # Credenciales SMTP y configuración (ignorado en Git)
├── .env.template         # Plantilla de configuración de ejemplo
├── config.json           # Umbrales de alergia y mapeo de municipios
├── requirements.txt      # Dependencias de Python
├── main.py               # Ejecutable y orquestador principal
│
├── src/
│   ├── config_loader.py  # Carga y validación de variables y config.json
│   ├── logger_setup.py   # Inicialización de logs rotativos
│   ├── pollen_client.py  # Descarga del CSV desde la API CKAN
│   ├── data_parser.py    # Procesador del CSV y clasificador de riesgos
│   ├── report_builder.py # Renderizador de la plantilla HTML con Jinja2
│   └── email_sender.py   # Conector SMTP para el envío del correo
│
├── reports/
│   └── last_report.html  # Copia del último informe HTML generado
└── logs/
    └── pollen_report.log # Archivo de log del sistema
```

---

## Requisitos previos

- Python 3.10 o superior.
- Una cuenta en un servicio de correo con servidor SMTP (como **Brevo**, Gmail, Outlook, etc.).

---

## Instalación

1. **Clonar o descargar el proyecto** en tu máquina.
2. Abre una terminal de PowerShell o CMD en la carpeta raíz del proyecto.
3. **Crear el entorno virtual de Python:**
   ```bash
   python -m venv .venv
   ```
4. **Activar el entorno virtual:**
   - En Windows (PowerShell):
     ```powershell
     .venv\Scripts\Activate.ps1
     ```
   - En Windows (CMD):
     ```cmd
     .venv\Scripts\activate.bat
     ```
5. **Instalar las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

---

## Configuración

### 1. Variables de entorno (`.env`)
Duplica el archivo `.env.template`, cámbialo de nombre a `.env` y rellena las variables de configuración:

```env
# Configuración del servidor SMTP (ejemplo con Brevo)
SMTP_HOST=smtp-relay.brevo.com
SMTP_PORT=587
SMTP_USER=tu_usuario_smtp_de_brevo
SMTP_PASSWORD=tu_contraseña_smtp_de_brevo

# Configuración del correo
EMAIL_SENDER=tu_correo_verificado_en_brevo@dominio.com
RECIPIENTS=destinatario1@gmail.com,destinatario2@yahoo.es

# Localidad para filtrar el informe
SELECTED_LOCALITY=Rivas Vaciamadrid
```
> [!IMPORTANT]
> Si utilizas **Brevo**, la dirección en `EMAIL_SENDER` debe ser obligatoriamente una dirección de correo **verificada como remitente** en tu panel de control de Brevo, de lo contrario, el correo se enviará exitosamente desde el script pero será bloqueado internamente por el servidor de Brevo.

### 2. Umbrales y Mapeos (`config.json`)
Puedes editar el archivo `config.json` para:
- Añadir o modificar el mapeo de nuevos municipios a los 10 captadores disponibles en Madrid (`ALCA`, `ALCO`, `ALER`, `ARAN`, `AYTM`, `COSL`, `FACF`, `GETA`, `ROZA`, `VILL`).
- Ajustar los valores límite (granos/m³) que determinan si el nivel de polen de cada taxón se considera **Medio** o **Alto**.

---

## Modo de uso

### Ejecución normal (Descarga, análisis y envío):
```bash
.venv\Scripts\python main.py
```
Este comando descargará los datos más recientes de la API de la Comunidad de Madrid, los procesará para la localidad de tu `.env`, generará el HTML y enviará los correos a los destinatarios.

### Ejecución de prueba local (Dry-run):
```bash
.venv\Scripts\python main.py --dry-run
```
Este comando hace todo el proceso de descarga y cálculo de datos, y guarda el informe generado en `reports/last_report.html`, pero **no realiza el envío por correo** ni se conecta al servidor SMTP. Es la opción recomendada para validar visualmente el diseño del informe.

### Sobrescribir localidad por línea de comandos:
```bash
.venv\Scripts\python main.py --dry-run --locality "Alcalá de Henares"
```

### Usar un archivo de datos CSV local (sin descargar de la API):
```bash
.venv\Scripts\python main.py --dry-run --csv "ruta/a/tus_datos.csv"
```

---

## Gestión de Logs y Errores

Cualquier problema durante la ejecución se guardará de forma estructurada en [logs/pollen_report.log](file:///c:/Users/Usuario/OneDrive/Documentos/Antigravity%20Proyects/InfomeAlergia/logs/pollen_report.log).
Si ocurre un fallo en el envío (por ejemplo, contraseña SMTP incorrecta, problemas de red o remitente rechazado), podrás ver los detalles de la excepción en el archivo de log para solucionar el problema rápidamente.

---

## Automatización en Windows

Para que el script se ejecute automáticamente todos los días a primera hora de la mañana:

1. Abre el **Programador de Tareas** de Windows.
2. Crea una **Tarea Básica** y nómbrala (ej. "Alerta Polen Madrid").
3. Configura el desencadenador: **Diariamente** a la hora deseada (ej. `08:00`).
4. Selecciona la acción: **Iniciar un programa**.
5. Rellena los campos con las rutas absolutas de tu máquina:
   - **Programa o script:** `C:\Ruta\Al\Proyecto\InfomeAlergia\.venv\Scripts\python.exe`
   - **Agregar argumentos:** `main.py`
   - **Iniciar en:** `C:\Ruta\Al\Proyecto\InfomeAlergia`
6. Guarda la tarea.
