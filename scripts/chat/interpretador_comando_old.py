
def validar_pergunta(pergunta: str) -> bool:
    if not pergunta.strip():
        return False
    if len(pergunta) < 5:
        return False
    return True
