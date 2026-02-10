from .perfil_destinatario import obter_destinatarios_por_tipo
from .gerador_mensagem import gerar_mensagem_email
from .disparador_email import enviar_email
import os
import datetime

def _exige_alerta(status: str) -> bool:
    s = (status or "").strip().lower()
    return s.startswith("próximo a data execução") or s == "atrasado"

def processar_alertas(tarefas: list[dict]) -> None:
    os.makedirs("logs", exist_ok=True)
    log_path = "logs/comunicacao.log"

    with open(log_path, "a", encoding="utf-8") as log:
        log.write(f"\n\n===== INÍCIO [{datetime.datetime.now()}] =====\n")

        for tarefa in tarefas:
            try:
                status = tarefa.get("status", "")
                log.write(f"[DEBUG] Tarefa: {tarefa.get('tarefa')} | Status: {status}\n")

                if not _exige_alerta(status):
                    log.write("[DEBUG] Status não exige alerta. Pulando...\n")
                    continue

                destinatarios = obter_destinatarios_por_tipo(tarefa)
                if not destinatarios:
                    log.write(f"[ERROR] {tarefa.get('tarefa')} | Nenhum destinatário configurado\n")
                    continue

                assunto, corpo = gerar_mensagem_email(tarefa)
                anexo = tarefa.get("arquivo_evidencia") if tarefa.get("evidencia_encontrada") else None

                sucesso = enviar_email(destinatarios, assunto, corpo, anexo)
                if sucesso:
                    log.write(f"[INFO] {tarefa.get('tarefa')} | E-mail enviado com sucesso para {', '.join(destinatarios)}\n")
                else:
                    log.write(f"[ERROR] {tarefa.get('tarefa')} | Falha no envio de e-mail\n")
            except Exception as e:
                log.write(f"[EXCEPTION] {tarefa.get('tarefa')} | Erro inesperado: {e}\n")

        log.write("===== FIM DO PROCESSAMENTO =====\n")
