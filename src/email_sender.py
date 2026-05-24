import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import List

logger = logging.getLogger(__name__)

class EmailSender:
    def __init__(self, config):
        self.host = config.get("smtp_host")
        self.port = config.get("smtp_port")
        self.user = config.get("smtp_user")
        self.password = config.get("smtp_password")
        self.sender = config.get("email_sender")
        self.recipients = config.get("recipients", [])

    def send_report(self, html_content: str, locality: str, overall_risk: str, date_str: str) -> bool:
        """Envía el reporte de polen por correo electrónico a los destinatarios configurados."""
        if not self.recipients:
            logger.error("No se han configurado destinatarios en el archivo .env")
            return False
            
        if not self.host or not self.port:
            logger.error("No se ha configurado el servidor SMTP (host/port) en el archivo .env")
            return False

        # Configurar asunto del correo según nivel de riesgo
        if overall_risk == "Alto":
            subject = f"⚠️ [ALERTA ALERGIA ALTA] Niveles de polen elevados en {locality} - {date_str}"
        elif overall_risk == "Medio":
            subject = f"🔔 [Alerta Polen Media] Niveles moderados en {locality} - {date_str}"
        else:
            subject = f"✅ [Informe Polen] Niveles bajos en {locality} - {date_str}"

        # Crear mensaje multipart
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = self.sender
        # Nota: mandamos a todos en una sola tanda o uno por uno. Mandarlos por Copia Oculta (Bcc) o Directamente es configurable.
        # Es mejor mandar un correo para cada destinatario o ponerlos en el To. Para un boletín, To a todos o mandar individual.
        # Vamos a mandarlo en un solo envío poniendo a los destinatarios en To o en Bcc.
        msg["To"] = ", ".join(self.recipients)

        # Crear versión en texto plano como alternativa
        text_fallback = (
            f"Informe de Alergia para {locality} ({date_str})\n"
            f"Nivel de riesgo global: {overall_risk}\n\n"
            "Por favor, abra este correo en un cliente de correo compatible con HTML para ver el informe completo."
        )

        msg.attach(MIMEText(text_fallback, "plain", "utf-8"))
        msg.attach(MIMEText(html_content, "html", "utf-8"))

        try:
            logger.info(f"Estableciendo conexión SMTP con {self.host}:{self.port} ...")
            # Usar SMTP normal y luego STARTTLS si es puerto 587
            server = smtplib.SMTP(self.host, self.port, timeout=20)
            
            # Identificarse con el servidor
            server.ehlo()
            
            if self.port == 587:
                logger.info("Iniciando TLS (STARTTLS)...")
                server.starttls()
                server.ehlo()
            
            # Iniciar sesión si se proporcionaron credenciales
            if self.user and self.password and self.password != "CAMBIA_ESTO_POR_TU_CONTRASEÑA":
                logger.info(f"Iniciando sesión en SMTP como {self.user}...")
                server.login(self.user, self.password)
            else:
                logger.warning("Enviando correo sin autenticación SMTP (o la contraseña es la de plantilla).")

            logger.info(f"Enviando correo a destinatarios: {self.recipients}...")
            # Enviar el correo
            server.sendmail(self.sender, self.recipients, msg.as_string())
            server.quit()
            logger.info("¡Correo enviado con éxito!")
            return True
            
        except Exception as e:
            logger.error(f"Error al enviar el correo a través de SMTP: {e}")
            return False
