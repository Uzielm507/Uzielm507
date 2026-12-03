# Instalación del portal municipal

## Requisitos
Docker Desktop con Docker Compose v2.20 o superior. En Windows usar WSL o Git Bash para el script. Mantener Docker abierto.

Desde la carpeta Municipio:

```bash
bash levantar.sh
```

Esperar a que ClamAV termine de descargar las firmas. Revisar `docker compose ps` y `docker compose logs clamav` si tarda. Abrir http://localhost:5173. API: http://localhost:8000/docs.

## Usuarios de prueba

| Correo | Contraseña | Rol |
|---|---|---|
| demo@mupa.gob.pa | demo1234 | Ciudadano |
| revisor@mupa.gob.pa | revisor1234 | Revisor 1 |
| revisor2@mupa.gob.pa | revisor1234 | Revisor 2 |
| director@mupa.gob.pa | director1234 | Director |

Las cuentas son locales de demostración. Los 35 permisos se reparten por orden de código entre los dos revisores. El director puede cambiar la asignación desde su bandeja.

## Prueba del flujo
1. Registrar un ciudadano con correo de prueba. Abrir http://localhost:8025 (Mailpit), copiar el código recibido y verificar la cuenta. También se puede usar el ciudadano demo.
2. Crear una solicitud, con fecha al menos 15 días hábiles en el futuro y un PDF limpio.
3. Entrar como director para consultar qué revisor tiene asignado el permiso. Entrar como ese revisor, abrir la solicitud y el PDF. Pasar a revisión y aprobar o rechazar con motivo.
4. Entrar como director y pulsar Enviar correo en la solicitud pendiente. Ver el mensaje en Mailpit.
5. Entrar como ciudadano, revisar el estado y el motivo. Si fue rechazado, usar Presentar de nuevo para iniciar otra solicitud.
6. Comprobar que el otro revisor no ve la solicitud y que no se puede notificar dos veces.

## Correo real (opcional)
Mailpit captura mensajes localmente, no los entrega a Internet. Para enviar correo real configurar en el `.env` de la raíz las variables `SMTP_HOST`, `SMTP_PORT`, `SMTP_TLS=1`, `SMTP_USER`, `SMTP_PASSWORD` y `SMTP_FROM` con los datos del proveedor SMTP (por ejemplo Gmail, puerto 587 y contraseña de aplicación si está habilitada). No compartir ese archivo. Ejecutar `docker compose up -d --build`.

Para apagar: `docker compose down`. No agregar `-v` si quieren conservar datos. Para actualizar una instalación existente, respaldar primero la base y los secretos, y ejecutar `docker compose up -d --build`.

## Alcance
Proyecto para demostración local. No publicar con cuentas demo. Las cuentas antiguas sin registro de verificación se consideran previamente habilitadas. Los tests originales de API que esperaban una sesión inmediata al registrarse o aprobación directa requieren adaptación al nuevo flujo. No se ha ejecutado Docker ni probado SMTP real en el entorno de preparación del ZIP.
