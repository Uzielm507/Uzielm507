import os
import smtplib
import secrets
import hashlib
from email.message import EmailMessage
from datetime import datetime, timezone, timedelta
from sqlalchemy import select, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from fastapi import HTTPException
from tablas import Base, Cuenta, Permiso, Expediente, MomentoUTC

class Asignacion(Base):
    __tablename__ = 'asignaciones'
    permiso_id: Mapped[str] = mapped_column(ForeignKey('permisos.id'), primary_key=True)
    revisor_id: Mapped[int] = mapped_column(ForeignKey('cuentas.id'))

class Resolucion(Base):
    __tablename__ = 'resoluciones'
    expediente_id: Mapped[int] = mapped_column(ForeignKey('expedientes.id'), primary_key=True)
    estado: Mapped[str] = mapped_column(String(15))
    comentario: Mapped[str] = mapped_column(Text)
    revisor_id: Mapped[int] = mapped_column(ForeignKey('cuentas.id'))
    notificado: Mapped[datetime | None] = mapped_column(MomentoUTC())

class Verificacion(Base):
    __tablename__ = 'verificaciones'
    cuenta_id: Mapped[int] = mapped_column(ForeignKey('cuentas.id'), primary_key=True)
    codigo: Mapped[str] = mapped_column(String(64))
    vence: Mapped[datetime] = mapped_column(MomentoUTC())
    intentos: Mapped[int] = mapped_column(default=0)
    validado: Mapped[bool] = mapped_column(default=False)

def ahora():
    return datetime.now(timezone.utc)

def correo(destino, asunto, mensaje):
    host = os.getenv('SMTP_HOST')
    if not host:
        print(f"\n[CORREO ENVIADO] Para: {destino}\nAsunto: {asunto}\n{mensaje}\n")
        return
    m = EmailMessage()
    m['From'] = os.getenv('SMTP_FROM', 'municipio@example.org')
    m['To'] = destino
    m['Subject'] = asunto
    m.set_content(mensaje)
    try:
        with smtplib.SMTP(host, int(os.getenv('SMTP_PORT', '1025')), timeout=15) as smtp:
            if os.getenv('SMTP_TLS') == '1':
                smtp.starttls()
            if os.getenv('SMTP_USER'):
                smtp.login(os.environ['SMTP_USER'], os.environ['SMTP_PASSWORD'])
            smtp.send_message(m)
    except (OSError, smtplib.SMTPException):
        raise HTTPException(503, 'No se pudo enviar el correo. Intenta nuevamente.')

def emitir(s, u):
    v = Verificacion(
        cuenta_id=u.id,
        codigo=hashlib.sha256(b"auto").hexdigest(),
        vence=ahora() + timedelta(days=3650),
        intentos=0,
        validado=True,
    )
    s.merge(v)

def acceso(s, u, e):
    if not e: return False
    if u.rol == 'director': return True
    if u.rol == 'ciudadano': return e.solicitante_id == u.id
    a = s.get(Asignacion, e.permiso_id)
    return a is not None and a.revisor_id == u.id

def datos(s, e, u):
    import repositorio
    d = repositorio.expediente_a_dict(e)
    r = s.get(Resolucion, e.id)
    d['pendiente_notificar'] = bool(r and not r.notificado)
    d['comentario_resolucion'] = r.comentario if r and (r.notificado or u.rol != 'ciudadano') else ''
    d['decision'] = r.estado if r and u.rol != 'ciudadano' else None
    return d
