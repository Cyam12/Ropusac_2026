# Integracion de correo con Google Apps Script

## Alcance

Flask conserva la funcion `enviar_correo()` y los parametros actuales. Cuando `GAS_WEB_APP_URL` y `GAS_API_TOKEN` estan configurados, el envio se realiza mediante Google Apps Script y Gmail. Si ambas variables estan vacias, se conserva el envio SMTP actual.

Si Apps Script esta configurado pero falla, el sistema informa el error y no reintenta automaticamente por SMTP. Esto evita enviar dos veces un mismo documento cuando Gmail pudo haberlo aceptado pero la respuesta se perdio.

Los PDF de cotizaciones y boletas siguen generandose/descargandose con los servicios existentes; el adjunto se transmite codificado en Base64. El endpoint limita el archivo a 10 MB.

## Configurar Google Apps Script

1. Crear un proyecto en Google Apps Script.
2. Copiar el contenido de `integraciones/google_apps_script_correo.gs` al editor.
3. Abrir **Configuracion del proyecto > Propiedades del script**.
4. Crear la propiedad `GAS_API_TOKEN` con un secreto aleatorio largo. No colocar el secreto en el codigo ni en GitHub.
5. En **Implementar > Nueva implementacion**, seleccionar **Aplicacion web**.
6. Configurar **Ejecutar como: Yo** y acceso **Cualquier usuario**. El acceso publico es necesario para que Render pueda llamar al endpoint sin iniciar sesion; la operacion queda protegida por el token secreto.
7. Implementar y copiar la URL que termina en `/exec`.

No compartir la URL junto con el token. Si el token se expone, cambiarlo en las propiedades del script y en Render.

## Configurar Render

Agregar estas variables en el servicio web de Render:

- `GAS_WEB_APP_URL`: URL de la implementacion de Apps Script terminada en `/exec`.
- `GAS_API_TOKEN`: exactamente el mismo secreto guardado en las propiedades del script.

No agregar estos valores al repositorio. El archivo `.env.example` contiene solo marcadores.

## Prueba recomendada

1. Desplegar esta rama en un servicio de prueba o entorno controlado.
2. Configurar ambas variables en Render.
3. Enviar una cotizacion de prueba a un correo propio y comprobar el PDF adjunto.
4. Probar una boleta de prueba ya emitida y comprobar el PDF adjunto.
5. Revisar los registros de envio y los logs de Render.
6. Solo despues de verificar ambas rutas, considerar fusionar la rama.

## Limites y seguridad

- Gmail y Apps Script aplican cuotas diarias y limites de destinatarios/adjuntos segun el tipo de cuenta.
- El script rechaza adjuntos mayores de 10 MB.
- No se incluye el token en las respuestas ni en los logs.
- La aplicacion web se despliega con acceso para cualquier usuario porque el backend de Render no inicia sesion en Google; el token actua como credencial del endpoint.
- No se realiza fallback automatico a SMTP ante un error de Apps Script para evitar duplicados.
