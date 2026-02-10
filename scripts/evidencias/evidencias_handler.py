
import sys
import os
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from scripts.monitoramento.atualizador_planilha import atualizar_status_planilha
from .extrator_pdf import extrair_texto_pdf
from .extrator_excel import extrair_texto_excel
from .associador_tarefa import associar_por_texto
from .interpretador_ia import interpretar_com_ia
from .log_eventos import log_evento
from datetime import datetime
from scripts.monitoramento.historico_entregas import periodo_e_janela, registrar_entrega  # registra no histórico
from zoneinfo import ZoneInfo
from datetime import datetime
from zoneinfo import ZoneInfo

from scripts.monitoramento.historico_entregas import periodo_e_janela, registrar_entrega
from scripts.monitoramento.leitor_planilha import carregar_planilha
from scripts.monitoramento.tarefas_handler import gerar_lista_de_tarefas
from scripts.monitoramento.atualizador_planilha import atualizar_status_planilha

TZ = ZoneInfo("America/Sao_Paulo")


def _registrar_entrega_aceita(tarefa_sugerida: str, tarefas: list[dict], caminho_arquivo: str) -> None:
    """
    Registra a entrega no histórico (historico_entregas.jsonl) e sincroniza a planilha.
    """
    if not tarefa_sugerida:
        return

    # Descobre a frequência da tarefa sugerida para calcular o período
    freq = next(
        (t["frequencia"] for t in tarefas
         if t.get("tarefa","").strip().lower() == tarefa_sugerida.strip().lower()),
        None
    )
    if not freq:
        return

    periodo_chave, janela_inicio, janela_fim = periodo_e_janela(freq, datetime.now(TZ))
    registrar_entrega(
        tarefa=tarefa_sugerida,
        frequencia=freq,
        periodo_chave=periodo_chave,
        janela_inicio=janela_inicio,
        janela_fim=janela_fim,
        arquivo_evidencia=caminho_arquivo
    )

    # Opcional: já sincroniza a planilha de controle para refletir na UI sem recarregar
    try:
        PLANILHA = "CONTROLE ENTREGAVEIS.xlsx"
# Garante que a tarefa da evidência seja marcada na lista antes de salvar
        for t in tarefas:
            if t.get("tarefa", "").strip().lower() == tarefa_sugerida.strip().lower():
                t["evidencia_encontrada"] = True
                t["arquivo_evidencia"] = caminho_arquivo

        print(tarefas)


        atualizar_status_planilha(PLANILHA, tarefas)
    except Exception as e:
        print(f"[WARN] Falha ao sincronizar planilha (opcional): {e}")

def json_ja_existente(caminho_arquivo: str) -> bool:
    jsonl_path = "dados/evidencias.jsonl"
    if not os.path.exists(jsonl_path):
        return False
    with open(jsonl_path, "r", encoding="utf-8") as f:
        for linha in f:
            try:
                registro = json.loads(linha)
                if registro.get("origem_arquivo") == caminho_arquivo:
                    return True
            except:
                continue
    return False

def gerar_id_incremental(caminho_arquivo: str) -> str:
    pasta = os.path.basename(os.path.dirname(caminho_arquivo))
    nome = os.path.splitext(os.path.basename(caminho_arquivo))[0]
    base_id = f"{pasta}_{nome}"
    jsonl_path = "dados/evidencias.jsonl"
    contador = 1
    if os.path.exists(jsonl_path):
        with open(jsonl_path, "r", encoding="utf-8") as f:
            for linha in f:
                try:
                    registro = json.loads(linha)
                    if registro.get("id", "").startswith(base_id):
                        contador += 1
                except:
                    continue
    return f"{base_id}_{contador:03d}"

def salvar_evidencia_json(resposta_ia, texto_original, caminho_arquivo):
    os.makedirs("dados", exist_ok=True)
    json_path = "dados/evidencias.jsonl"

    if json_ja_existente(caminho_arquivo):
        log_evento("ignorado", f"Arquivo já embutido anteriormente: {caminho_arquivo}")
        return

    registro = {
        "id": gerar_id_incremental(caminho_arquivo),
        "colaborador": resposta_ia.get("colaborador", ""),
        "tipo": resposta_ia.get("tipo_documento", resposta_ia.get("tarefa_sugerida", "")),
        "data_documento": resposta_ia.get("data_documento", datetime.now().strftime("%Y-%m-%d")),
        "origem_arquivo": caminho_arquivo,
        "resumo_texto": resposta_ia.get("resumo", texto_original[:300].replace("\n", " ")),
        "texto_original": texto_original[:2000],
        "classificacao_ia": resposta_ia.get("tarefa_sugerida", ""),
        "justificativa_ia": resposta_ia.get("justificativa", ""),
        "score_ia": resposta_ia.get("score_confianca", 0.0),
        "data_indexacao": datetime.now().isoformat(),
        "precisa_reprocessar": resposta_ia.get("score_confianca", 0.0) < 0.7
    }

    with open(json_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")

def salvar_resposta_ia_txt(resposta_ia, caminho_arquivo):
    pasta_origem = os.path.dirname(caminho_arquivo)
    pasta_evidencias = os.path.join(pasta_origem, "evidencias")
    os.makedirs(pasta_evidencias, exist_ok=True)
    nome_base = os.path.splitext(os.path.basename(caminho_arquivo))[0]
    caminho_saida = os.path.join(pasta_evidencias, f"{nome_base}.txt")
    with open(caminho_saida, "w", encoding="utf-8") as f:
        f.write(str(resposta_ia))

def processar_arquivo(caminho_arquivo, tarefas: list):
    if not os.path.exists(caminho_arquivo):
        log_evento("ignorado", f"Arquivo não encontrado (talvez já renomeado): {caminho_arquivo}")
        return
    if "_DONE" in os.path.basename(caminho_arquivo):
        log_evento("ignorado", f"Arquivo já processado (nome contém _DONE): {caminho_arquivo}")
        return

    log_evento("evidencia", f"Detectado novo arquivo: {caminho_arquivo}")

    if caminho_arquivo.lower().endswith(".pdf"):
        texto = extrair_texto_pdf(caminho_arquivo)
    elif caminho_arquivo.lower().endswith(".xlsx"):
        texto = extrair_texto_excel(caminho_arquivo)
    else:
        log_evento("ignorado", f"Tipo de arquivo não suportado: {caminho_arquivo}")
        return

    nome_pasta_origem = os.path.basename(os.path.dirname(caminho_arquivo))
    resposta_ia = interpretar_com_ia(texto, tarefas, nome_pasta_origem)

    # Captura variáveis usadas adiante
    tarefa_sugerida = (resposta_ia.get("tarefa_sugerida") or "").strip()
    try:
        score = float(resposta_ia.get("score_confianca") or 0.0)
    except Exception:
        score = 0.0

    # Evidências auxiliares para auditoria
    salvar_evidencia_json(resposta_ia, texto, caminho_arquivo)
    salvar_resposta_ia_txt(resposta_ia, caminho_arquivo)

    # Branch IA aceita
    if score >= 0.7:
        for tarefa in tarefas:
            if tarefa['tarefa'].strip().lower() == tarefa_sugerida.lower():
                tarefa['evidencia_encontrada'] = True
                tarefa['confianca_match'] = score
                tarefa['metodo'] = 'IA'

                base, ext = os.path.splitext(caminho_arquivo)
                novo_nome = base + "_DONE" + ext
                try:
                    os.rename(caminho_arquivo, novo_nome)
                    log_evento("renomeado", f"Arquivo renomeado como: {os.path.basename(novo_nome)}")
                except Exception as e:
                    log_evento("erro", f"Falha ao renomear arquivo: {e}")

                caminho_final = novo_nome if os.path.exists(novo_nome) else caminho_arquivo
                tarefa['arquivo_evidencia'] = caminho_final

                if tarefa_sugerida:
                    _registrar_entrega_aceita(tarefa_sugerida, tarefas, caminho_final)

                atualizar_status_planilha("CONTROLE ENTREGAVEIS.xlsx", tarefas)
                
                # Tenta atualizar session_state apenas se Streamlit estiver disponível
                try:
                    import streamlit as st
                    if hasattr(st, 'session_state'):
                        st.session_state.tarefas = tarefas
                        log_evento("ui", "st.session_state.tarefas sincronizado após processar_arquivo()")
                except (ImportError, RuntimeError, AttributeError):
                    # Streamlit não está disponível (rodando em background via watchdog)
                    # Isso é normal e esperado - a UI será atualizada no próximo reload
                    pass
                
                return

    # Fallback por texto (sem IA aceita)
    tarefa_match, score_fb = associar_por_texto(texto, tarefas)
    if tarefa_match:
        tarefa_match['evidencia_encontrada'] = True
        tarefa_match['confianca_match'] = round(score_fb, 2)
        tarefa_match['metodo'] = 'fallback'
        tarefa_match['arquivo_evidencia'] = caminho_arquivo

        _registrar_entrega_aceita(tarefa_match['tarefa'], tarefas, caminho_arquivo)

        log_evento("fallback", f"Match por texto: {tarefa_match['tarefa']} (score={score_fb:.2f})")
        atualizar_status_planilha("CONTROLE ENTREGAVEIS.xlsx", tarefas)
    else:
        log_evento("falha", f"Nenhuma tarefa reconhecida para {caminho_arquivo}")
    

