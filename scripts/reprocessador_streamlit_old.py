# scripts/reprocessador_streamlit.py

import streamlit as st
import pandas as pd
import json
import os
from scripts.interpretador_ia import interpretar_com_ia
from scripts.evidencias.evidencias_handler import salvar_evidencia_json

# Caminho dos metadados existentes
METADATA_PATH = "vectordb/metadata.json"

st.title("🔁 Reprocessamento de Evidências com Problemas")

# Verificação de arquivo
if not os.path.exists(METADATA_PATH):
    st.error("Arquivo de metadados não encontrado. Rode a indexação primeiro.")
    st.stop()

# Carregar os dados
with open(METADATA_PATH, "r", encoding="utf-8") as f:
    evidencias = json.load(f)

# Filtrar os que precisam reprocessar
pendentes = [ev for ev in evidencias if ev.get("precisa_reprocessar") == True]

if not pendentes:
    st.success("🎉 Nenhuma evidência pendente de reprocessamento.")
    st.stop()

st.info(f"📄 {len(pendentes)} documentos precisam de reinterpretação.")

# Mostrar evidências uma a uma
for ev in pendentes:
    with st.expander(f"{ev.get('id')} – {ev.get('tipo')} – {ev.get('colaborador')}"):
        st.markdown(f"**Arquivo Original:** {ev.get('origem_arquivo')}")
        st.markdown(f"**Texto Original:**\n\n```{ev.get('texto_original')[:1000]}```")

        if st.button(f"Reprocessar {ev['id']}"):
            try:
                tarefas_exemplo = [ev.get("tipo", "Outros")]
                nova_resposta = interpretar_com_ia(ev["texto_original"], tarefas_exemplo)
                salvar_evidencia_json(nova_resposta, ev["texto_original"], ev["origem_arquivo"])
                st.success("✅ Documento reprocessado com sucesso!")
            except Exception as e:
                st.error(f"❌ Erro ao reprocessar: {e}")
