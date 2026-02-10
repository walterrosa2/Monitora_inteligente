# run_app.py
import socket
import subprocess

# Detecta IP local da máquina
ip_local = socket.gethostbyname(socket.gethostname())

print(f"🌐 Iniciando Streamlit em Localhost")
#subprocess.run(["streamlit", "run", "app.py", "--server.address", "localhost"])
subprocess.run(["streamlit", "run", "app.py", "--server.address", "localhost", "--server.port", "8591"])
