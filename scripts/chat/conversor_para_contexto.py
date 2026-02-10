
def gerar_contexto_tarefas(tarefas: list[dict]) -> str:
    linhas = []
    for t in tarefas:
        nome = t.get("tarefa", "Sem nome")
        status = t.get("status", "INDEFINIDO")
        evidencia = "com evidência" if t.get("evidencia_encontrada") else "sem evidência"
        prazo = t.get("data_limite", "sem data")
        linhas.append(f"- {nome}: status {status}, {evidencia}, data limite {prazo}")
    return "\n".join(linhas)
