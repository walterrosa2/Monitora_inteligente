
import smtplib
import ssl
from email.message import EmailMessage
import json
import os

def enviar_email(destinatarios: list[str], assunto: str, corpo: str, anexo: str | None = None) -> bool:
    try:
        with open("config/email_config.json", "r", encoding="utf-8") as f:
            cfg = json.load(f)

        msg = EmailMessage()
        msg["Subject"] = assunto
        msg["From"] = cfg["from"]
        msg["To"] = ", ".join(destinatarios)
        msg.set_content(corpo)

        if anexo and os.path.exists(anexo):
            with open(anexo, "rb") as af:
                data = af.read()
                msg.add_attachment(data, maintype="application", subtype="octet-stream", filename=os.path.basename(anexo))

        context = ssl.create_default_context()
        with smtplib.SMTP(cfg["host"], cfg["port"]) as server:
            server.starttls(context=context)
            server.login(cfg["from"], cfg["password"])
            server.send_message(msg)


        return True
    except Exception as e:
        print(f"Erro ao enviar e-mail: {e}")
        return False
