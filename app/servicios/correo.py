import hmac
import smtplib
import requests

from email.message import (
    EmailMessage
)

from flask import current_app


# =========================================================
# ERROR
# =========================================================

class ErrorCorreo(
    Exception
):

    pass


# =========================================================
# ENVIAR POR GOOGLE APPS SCRIPT
# =========================================================

def enviar_correo_apps_script(
    destinatario,
    asunto,
    cuerpo,
    archivo=None,
    nombre_archivo=None
):

    url = current_app.config.get(
        "GAS_WEB_APP_URL"
    )

    token = current_app.config.get(
        "GAS_API_TOKEN"
    )

    if not url or not token:

        raise ErrorCorreo(
            "La integración con Google Apps Script no está configurada completamente."
        )

    if not destinatario:

        raise ErrorCorreo(
            "El destinatario no tiene correo electrónico."
        )

    datos = {
        "token": token,
        "destinatario": destinatario,
        "asunto": asunto,
        "cuerpo": cuerpo,
        "nombre_archivo": nombre_archivo or "documento.pdf",
        "archivo_base64": (
            archivo.hex()
            if False
            else None
        )
    }

    if archivo:
        import base64

        datos["archivo_base64"] = base64.b64encode(
            archivo
        ).decode("ascii")

    try:

        respuesta = requests.post(
            url,
            json=datos,
            timeout=(8, 30),
            allow_redirects=True
        )

        respuesta.raise_for_status()

        try:
            resultado = respuesta.json()
        except ValueError as error:
            raise ErrorCorreo(
                "Google Apps Script devolvió una respuesta no válida. Verifique que la aplicación web esté desplegada con acceso permitido."
            ) from error

        if not isinstance(resultado, dict) or not resultado.get("ok"):
            mensaje = (
                resultado.get("error")
                if isinstance(resultado, dict)
                else None
            )

            raise ErrorCorreo(
                mensaje or "Google Apps Script no confirmó el envío del correo."
            )

    except requests.RequestException as error:

        current_app.logger.exception(
            "ERROR DE CONEXION CON GOOGLE APPS SCRIPT"
        )

        raise ErrorCorreo(
            "No fue posible conectar con Google Apps Script."
        ) from error


# =========================================================
# ENVIAR CORREO
# =========================================================

def enviar_correo(
    destinatario,
    asunto,
    cuerpo,
    archivo=None,
    nombre_archivo=None
):

    gas_url = current_app.config.get(
        "GAS_WEB_APP_URL"
    )

    gas_token = current_app.config.get(
        "GAS_API_TOKEN"
    )

    if gas_url or gas_token:

        enviar_correo_apps_script(
            destinatario=destinatario,
            asunto=asunto,
            cuerpo=cuerpo,
            archivo=archivo,
            nombre_archivo=nombre_archivo
        )

        return

    host = current_app.config.get(
        "SMTP_HOST"
    )

    port = current_app.config.get(
        "SMTP_PORT"
    )

    usuario = current_app.config.get(
        "SMTP_USER"
    )

    password = current_app.config.get(
        "SMTP_PASSWORD"
    )

    remitente = current_app.config.get(
        "SMTP_FROM_EMAIL"
    )

    nombre_remitente = (
        current_app.config.get(
            "SMTP_FROM_NAME"
        )
        or "ROPUSAC"
    )

    usar_tls = current_app.config.get(
        "SMTP_USE_TLS",
        True
    )

    usar_ssl = current_app.config.get(
        "SMTP_USE_SSL",
        False
    )

    # =====================================================
    # VALIDACION
    # =====================================================

    if not host:

        raise ErrorCorreo(
            "SMTP_HOST no está configurado."
        )

    if not port:

        raise ErrorCorreo(
            "SMTP_PORT no está configurado."
        )

    if not remitente:

        raise ErrorCorreo(
            (
                "SMTP_FROM_EMAIL "
                "no está configurado."
            )
        )

    if not destinatario:

        raise ErrorCorreo(
            (
                "El destinatario "
                "no tiene correo electrónico."
            )
        )

    # =====================================================
    # MENSAJE
    # =====================================================

    mensaje = EmailMessage()

    mensaje[
        "Subject"
    ] = asunto

    mensaje[
        "From"
    ] = (
        f"{nombre_remitente} "
        f"<{remitente}>"
    )

    mensaje[
        "To"
    ] = destinatario

    mensaje.set_content(
        cuerpo
    )

    # =====================================================
    # PDF
    # =====================================================

    if archivo:

        mensaje.add_attachment(
            archivo,
            maintype="application",
            subtype="pdf",
            filename=(
                nombre_archivo
                or "documento.pdf"
            )
        )

    # =====================================================
    # CONEXION
    # =====================================================

    try:

        if usar_ssl:

            servidor = smtplib.SMTP_SSL(
                host,
                port,
                timeout=8
            )

        else:

            servidor = smtplib.SMTP(
                host,
                port,
                timeout=8
            )

        with servidor:

            servidor.ehlo()

            if (
                usar_tls
                and not usar_ssl
            ):

                servidor.starttls()

                servidor.ehlo()

            if usuario:

                servidor.login(
                    usuario,
                    password
                )

            servidor.send_message(
                mensaje
            )

    except (
        smtplib.SMTPException,
        OSError
    ) as error:

        current_app.logger.exception(
            "ERROR EN CONEXION O ENVIO SMTP "
            "hacia %s:%s",
            host,
            port
        )

        raise ErrorCorreo(
            (
                "No fue posible enviar "
                "el correo electrónico."
            )
        ) from error
