from __future__ import annotations

import asyncio
import smtplib
from email.message import EmailMessage
from email.utils import formataddr
from typing import Optional

from app.core.config import get_settings


def _build_message(subject: str, body: str, to: str, sender: str, sender_name: str | None) -> EmailMessage:
    msg = EmailMessage()
    msg["Subject"] = subject
    if sender_name:
        msg["From"] = formataddr((sender_name, sender))
    else:
        msg["From"] = sender
    msg["To"] = to
    msg.set_content(body)
    return msg


def _send_email_sync(to: str, subject: str, body: str) -> None:
    s = get_settings()
    host = s.smtp_host
    port = s.smtp_port
    user = s.smtp_user
    password = s.smtp_password
    sender = s.smtp_from or (user or "no-reply@example.com")
    sender_name = s.smtp_from_name
    use_tls = bool(s.smtp_use_tls)
    use_ssl = bool(s.smtp_use_ssl)

    if not host:
        # Fallback in development: print to console
        print(f"[DEV EMAIL] To: {to} | Subject: {subject} | Body: {body}")
        return

    msg = _build_message(subject, body, to, sender, sender_name)

    if use_ssl:
        with smtplib.SMTP_SSL(host, port) as server:
            if user and password:
                server.login(user, password)
            server.send_message(msg)
            return
    # TLS or plain
    with smtplib.SMTP(host, port) as server:
        if use_tls:
            server.starttls()
        if user and password:
            server.login(user, password)
        server.send_message(msg)


async def send_email(to: str, subject: str, body: str) -> None:
    # Avoid blocking the event loop by using a thread
    await asyncio.to_thread(_send_email_sync, to, subject, body)
