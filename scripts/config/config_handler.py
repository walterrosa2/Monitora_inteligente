import json, os

CONFIG_DIR = "config"
DEST_PATH   = os.path.join(CONFIG_DIR, "destinatarios.json")
EMAIL_PATH  = os.path.join(CONFIG_DIR, "email_config.json")

os.makedirs(CONFIG_DIR, exist_ok=True)

# ---------- Destinatários ----------
def load_destinatarios() -> dict:
    if not os.path.exists(DEST_PATH):
        with open(DEST_PATH, "w", encoding="utf-8") as f:
            json.dump({}, f, indent=2, ensure_ascii=False)
    with open(DEST_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def save_destinatarios(data: dict) -> None:
    with open(DEST_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# ---------- Config. SMTP ----------
def load_email_cfg() -> dict:
    if not os.path.exists(EMAIL_PATH):
        modelo = {"host":"smtp.exemplo.com","port":587,"from":"seu@email.com","password":"senha"}
        with open(EMAIL_PATH, "w", encoding="utf-8") as f:
            json.dump(modelo, f, indent=2)
    with open(EMAIL_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def save_email_cfg(data: dict) -> None:
    with open(EMAIL_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
