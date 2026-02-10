import pdfplumber
import pytesseract
from pdf2image import convert_from_path
import os
import ctypes  # 👈 IMPORTAÇÃO FALTANTE

def caminho_sem_unicode(caminho: str) -> str:
    buf = ctypes.create_unicode_buffer(260)
    ctypes.windll.kernel32.GetShortPathNameW(caminho, buf, 260)
    return buf.value

def extrair_texto_pdf(caminho_pdf: str) -> str:
    texto_extraido = ""

    # PRIMEIRA TENTATIVA: abrir com pdfplumber
    try:
        with pdfplumber.open(caminho_pdf) as pdf:
            for pagina in pdf.pages:
                texto = pagina.extract_text()
                if texto:
                    texto_extraido += texto + "\n"
        if texto_extraido.strip():
            return texto_extraido
    except Exception as e:
        print(f"[EXTRAÇÃO TEXTO] Erro ao abrir com pdfplumber: {e}")

    # SEGUNDA TENTATIVA: fallback via OCR (pdf2image + pytesseract)
    try:
        caminho_convertido = caminho_sem_unicode(caminho_pdf)
        imagens = convert_from_path(caminho_convertido)
        for img in imagens:
            texto_extraido += pytesseract.image_to_string(img)
    except Exception as e:
        print(f"[OCR GERAL] Erro inesperado: {e}")

    return texto_extraido
