import pandas as pd
import os
import json
from datetime import datetime
from scripts.monitoramento.leitor_planilha import carregar_planilha
from scripts.monitoramento.atualizador_planilha import atualizar_status_planilha
from scripts.monitoramento.tarefas_handler import gerar_lista_de_tarefas

PLANILHA_CAMINHO = "CONTROLE ENTREGAVEIS.xlsx"
METADATA_PATH = "vectordb/metadata.json"

def atualizar_status_de_todas_tarefas():
    if not os.path.exists(PLANILHA_CAMINHO) or not os.path.exists(METADATA_PATH):
        print("❌ Planilha ou metadados não encontrados.")
        return

    # Carrega planilha e tarefas
    df = carregar_planilha(PLANILHA_CAMINHO)
    tarefas = gerar_lista_de_tarefas(df)

    # Carrega evidências
    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        evidencias = json.load(f)

    # Vincula evidências às tarefas
    for tarefa in tarefas:
        tarefa_nome = tarefa['tarefa'].strip().lower()
        tarefa['evidencia_encontrada'] = False
        tarefa['arquivo_evidencia'] = ""

        for ev in evidencias:
            if isinstance(ev, dict):
                # compatibilidade com chave 'classificacao_ia' ou 'tarefa_sugerida'
                nome_ev = ev.get("classificacao_ia") or ev.get("tarefa_sugerida", "")
                if nome_ev.strip().lower() == tarefa_nome:
                    tarefa['evidencia_encontrada'] = True
                    tarefa['arquivo_evidencia'] = ev.get("origem_arquivo", "")
                    break


    # Atualiza planilha
    atualizado = atualizar_status_planilha(PLANILHA_CAMINHO, tarefas)
    if atualizado:
        print("✅ Status das tarefas atualizado com sucesso.")
    else:
        print("⚠️ Falha ao atualizar planilha.")