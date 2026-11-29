/**
 * ROPUSAC - Puente de correo para Flask.
 *
 * Configuracion obligatoria:
 * 1. En Apps Script: Configuracion del proyecto > Propiedades del script.
 * 2. Crear la propiedad GAS_API_TOKEN con el mismo secreto configurado en Render.
 * 3. Implementar como Aplicacion web ejecutada por tu cuenta y con acceso
 *    para cualquier usuario. El token protege el endpoint.
 *
 * No guardar el token en este archivo ni subirlo a GitHub.
 */

function doPost(e) {
  try {
    if (!e || !e.postData || !e.postData.contents) {
      return respuestaJson({
        ok: false,
        error: "Solicitud vacia."
      });
    }

    var datos = JSON.parse(e.postData.contents);
    var tokenEsperado = PropertiesService
      .getScriptProperties()
      .getProperty("GAS_API_TOKEN");

    if (!tokenEsperado) {
      return respuestaJson({
        ok: false,
        error: "Falta configurar GAS_API_TOKEN en las propiedades del script."
      });
    }

    if (!datos.token || datos.token !== tokenEsperado) {
      return respuestaJson({
        ok: false,
        error: "No autorizado."
      });
    }

    if (!datos.destinatario || !datos.asunto || typeof datos.cuerpo !== "string") {
      return respuestaJson({
        ok: false,
        error: "Faltan destinatario, asunto o cuerpo."
      });
    }

    var opciones = {
      to: String(datos.destinatario),
      subject: String(datos.asunto),
      body: datos.cuerpo,
      name: "ROPUSAC"
    };

    if (datos.archivo_base64) {
      var bytes = Utilities.base64Decode(datos.archivo_base64);
      var limiteBytes = 10 * 1024 * 1024;

      if (bytes.length > limiteBytes) {
        return respuestaJson({
          ok: false,
          error: "El archivo supera el limite permitido de 10 MB."
        });
      }

      var nombreArchivo = String(datos.nombre_archivo || "documento.pdf")
        .replace(/[\\/\\\\]/g, "_");

      opciones.attachments = [
        Utilities.newBlob(bytes, "application/pdf", nombreArchivo)
      ];
    }

    MailApp.sendEmail(opciones);

    return respuestaJson({
      ok: true,
      mensaje: "Correo enviado correctamente."
    });

  } catch (error) {
    console.error(error);

    return respuestaJson({
      ok: false,
      error: "No fue posible procesar el envio: " + String(error.message || error)
    });
  }
}

function respuestaJson(datos) {
  return ContentService
    .createTextOutput(JSON.stringify(datos))
    .setMimeType(ContentService.MimeType.JSON);
}
