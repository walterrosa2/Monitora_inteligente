
def gerar_mensagem_email(tarefa: dict) -> tuple[str, str]:
    nome = tarefa.get("tarefa", "Tarefa não especificada")
    status = tarefa.get("status", "INDEFINIDO")
    data = tarefa.get("data_limite", "sem data")
    evidencia = "Sim" if tarefa.get("evidencia_encontrada") else "Não"
    anexo = tarefa.get("arquivo_evidencia", "Nenhum")

    assunto = f"[ALERTA DP] {nome.capitalize()} – Status: {status}"
    corpo = f"""Prezados,

A tarefa "{nome}" está com status: {status}
Data limite: {data}
Evidência: {evidencia}
Arquivo: {anexo if evidencia == 'Sim' else 'Não enviado'}

Por favor, providenciar a conclusão ou justificativa.

Atenciosamente,
Agente Inteligente – Departamento Pessoal
"""
    return assunto, corpo
