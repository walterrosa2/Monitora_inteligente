# scripts/utils.py
import os

def inicializar_pastas():
    os.makedirs("logs", exist_ok=True)
    os.makedirs("entrada", exist_ok=True)
    os.makedirs("saida", exist_ok=True)
    os.makedirs("config", exist_ok=True)
