import pandas as pd

def extrair_texto_excel(caminho_arquivo: str) -> str:
    texto_total = ""
    try:
        xls = pd.ExcelFile(caminho_arquivo)
        for nome_aba in xls.sheet_names:
            df = xls.parse(nome_aba)
            texto_total += df.to_string(index=False) + "\n"
    except Exception as e:
        texto_total += f"[Erro ao ler planilha: {e}]"
    return texto_total
