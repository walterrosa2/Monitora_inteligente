from difflib import SequenceMatcher

def similaridade(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

def associar_por_texto(texto: str, lista_tarefas: list, limiar=0.35):
    matches = []
    for tarefa in lista_tarefas:
        score = similaridade(texto, tarefa['tarefa'])
        if score >= limiar:
            matches.append((tarefa, score))
    matches.sort(key=lambda x: x[1], reverse=True)
    return matches[0] if matches else (None, 0.0)
