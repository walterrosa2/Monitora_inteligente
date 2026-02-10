import streamlit as st
st.set_page_config(page_title="Alplastic - Painel de Obrigações DP", layout="wide")
import json
import sys
import os
import pandas as pd
import glob
import unicodedata
import logging

# 🔧 Desativa todos os handlers antigos (inclusive RotatingFileHandler)
for handler in logging.root.handlers[:]:
    logging.root.removeHandler(handler)

# 🔧 Reconfigura logging básico apenas para console
logging.basicConfig(level=logging.INFO)

# 🔧 Força substituição do logger "status" (usado em calculador_status)
logger_status = logging.getLogger("status")
logger_status.handlers.clear()
logger_status.addHandler(logging.NullHandler())



from scripts.monitoramento.indexador import executar_indexacao
from scripts.chat.chat_handler import chat_ia_local
from scripts.monitoramento.leitor_planilha import carregar_planilha
from scripts.monitoramento.tarefas_handler import gerar_lista_de_tarefas
from scripts.evidencias.observador_watchdog import iniciar_monitoramento
from scripts.monitoramento.atualizador_status import atualizar_status_de_todas_tarefas
from scripts.monitoramento.agendador import iniciar_agendamento
from scripts.evidencias.observador_watchdog import refresh_observer



# Atualiza status de todas as tarefas com base nos documentos existentes
atualizar_status_de_todas_tarefas()

# Inicia agendamento diário às 09:00
iniciar_agendamento()


#executar_indexacao()



# Garante que o diretório raiz (P2) está no sys.path
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from scripts.evidencias.observador_watchdog import start_observer
from scripts.evidencias.evidencias_handler import processar_arquivo, json_ja_existente
from scripts.monitoramento.atualizador_metadata import gerar_metadata
import glob


def _norm(s: str) -> str:
    return unicodedata.normalize("NFKD", s).encode("ASCII", "ignore").decode().strip().upper()

# Carregar a planilha de tarefas
df = carregar_planilha("CONTROLE ENTREGAVEIS.xlsx")
tarefas = gerar_lista_de_tarefas(df)


# Depois de carregar o df:
mapa_cols = {_norm(c): c for c in df.columns}
col_pasta = mapa_cols.get("ENDERECO PASTA") or mapa_cols.get("ENDERECO_PASTA")

# -----------------------------
# 1) Carrega ENDERECO_PASTA de forma segura
# -----------------------------
for i, row in df.iterrows():
    if i < len(tarefas):
        pasta = ""

        # 1) tenta coluna normalizada
        if col_pasta:
            pasta = row.get(col_pasta, "")

        # 2) fallback explícito caso a normalização não tenha localizado
        if not pasta:
            pasta = row.get("ENDEREÇO PASTA", "")

        # 3) converte qualquer coisa em string segura
        if pd.isna(pasta):
            pasta = ""
        else:
            pasta = str(pasta).strip()

        tarefas[i]["ENDERECO_PASTA"] = pasta

# -----------------------------
# 2) Saneamento global para evitar floats ou NaN
# -----------------------------
for t in tarefas:
    p = t.get("ENDERECO_PASTA")

    if p is None or pd.isna(p):
        t["ENDERECO_PASTA"] = ""
    else:
        t["ENDERECO_PASTA"] = str(p).strip()



# Anexar os caminhos das pastas - COM TRATAMENTO DE NaN
for i, row in df.iterrows():
    if i < len(tarefas):
        pasta_valor = row.get("ENDEREÇO PASTA", "")
        # Trata valores NaN da planilha
        if pd.isna(pasta_valor):
            pasta_valor = ""
        else:
            pasta_valor = str(pasta_valor).strip()
        tarefas[i]["ENDERECO_PASTA"] = pasta_valor

st.session_state.tarefas = tarefas
refresh_observer(tarefas)


def _processar_existentes_so_novas(tarefas, pastas_ja_registradas: set[str]):
    novos = []
    for t in tarefas:
        p = t.get("ENDERECO_PASTA", "")
        # Garante que p é sempre string
        if pd.isna(p):
            p = ""
        else:
            p = str(p).strip()
        
        if p and os.path.exists(p) and p not in pastas_ja_registradas:
            novos.append(p)
    # processe PDFs/XLSX desses diretórios
    for pasta in novos:
        for arq in glob.glob(os.path.join(pasta, "*.pdf")) + glob.glob(os.path.join(pasta, "*.xlsx")):
            if "_DONE" not in arq and not json_ja_existente(arq):
                processar_arquivo(arq, tarefas)

# === ⚙️ Varredura inicial de arquivos existentes ===
arquivos_processados = 0
for tarefa in tarefas:
    pasta = tarefa.get("ENDERECO_PASTA", "")
    
    # Trata valores NaN antes de usar os.path.exists()
    if pd.isna(pasta):
        pasta = ""
    else:
        pasta = str(pasta).strip()
    
    if not pasta or not os.path.exists(pasta):
        continue

    arquivos = glob.glob(os.path.join(pasta, "*.pdf")) + glob.glob(os.path.join(pasta, "*.xlsx"))
    for arquivo in arquivos:
        if "_DONE" not in arquivo and not json_ja_existente(arquivo):
            processar_arquivo(arquivo, tarefas)
            st.session_state.tarefas = tarefas
            arquivos_processados += 1
            st.session_state.tarefas = tarefas


atualizar_status_de_todas_tarefas()

# Atualiza metadata após processar arquivos
gerar_metadata()  # Atualiza metadata.json com base no evidencias.jsonl

# === 🛡️ Inicia o monitoramento contínuo com Watchdog ===
if not st.session_state.get("watchdog_running", False):
    observer = start_observer(tarefas)
    st.session_state.observer = observer
    st.session_state.watchdog_running = True

# === ✅ Notificação de processamento inicial ===
if arquivos_processados > 0:
    st.success(f"🚀 {arquivos_processados} arquivo(s) foram processados automaticamente ao iniciar a aplicação.")
else:
    st.info("Nenhum novo arquivo detectado nas pastas monitoradas ao iniciar.")


# Inicializa pastas como logs/, entrada/, etc.
from scripts.utils import inicializar_pastas
inicializar_pastas()

from scripts.monitoramento.leitor_planilha import carregar_planilha
from scripts.monitoramento.tarefas_handler import gerar_lista_de_tarefas
from scripts.comunicacao.comunicacao_handler import processar_alertas


st.title("📊 Monitoramento Inteligente do Departamento Pessoal")

# Sessão de estado para armazenar tarefas e watchdog
if 'tarefas' not in st.session_state:
    st.session_state.tarefas = []
if 'watchdog_running' not in st.session_state:
    st.session_state.watchdog_running = False
    st.session_state.observer = None

menu = st.sidebar.radio(
    "Navegação",
    [
        "📁 Tarefas Monitoradas",
        "📤 Upload e Classificação de Documentos",
        "📧 Envio de Alertas",
        "🤖 Chat Controle",
        "💬 Chat Documentos",
        "🛡️ Monitoramento",
        "⚙️ Configurações",
        "⚙️ Histórico de Documentos",
    ]
)

# Caminho da planilha base
caminho_planilha = "CONTROLE ENTREGAVEIS.xlsx"

# Após carregar a planilha no início
df = carregar_planilha("CONTROLE ENTREGAVEIS.xlsx")
tarefas = gerar_lista_de_tarefas(df)

# Anexa o endereço da pasta a cada tarefa - COM TRATAMENTO DE NaN
for i, row in df.iterrows():
    if i < len(tarefas):
        pasta_valor = row.get('ENDEREÇO PASTA', '')
        # Trata valores NaN
        if pd.isna(pasta_valor):
            pasta_valor = ''
        else:
            pasta_valor = str(pasta_valor).strip()
        tarefas[i]['ENDERECO_PASTA'] = pasta_valor

st.session_state.tarefas = tarefas

# Inicia monitoramento apenas 1x
if not st.session_state.get("watchdog_running", False):
    from scripts.evidencias.observador_watchdog import start_observer
    obs = start_observer(tarefas)
    st.session_state.observer = obs
    st.session_state.watchdog_running = True



# -----------------------------------------------------------------------------
# Página 1: Tarefas Monitoradas
# -----------------------------------------------------------------------------
if menu == "📁 Tarefas Monitoradas":
    st.header("📁 Tarefas em Monitoramento")

    if os.path.exists(caminho_planilha):
        tarefas = st.session_state.get("tarefas", [])


        # Anexa endereço de pasta lido da planilha - COM TRATAMENTO DE NaN
        for i, row in df.iterrows():
            if i < len(tarefas):
                pasta_valor = row.get('ENDEREÇO PASTA', '')
                # Trata valores NaN
                if pd.isna(pasta_valor):
                    pasta_valor = ''
                else:
                    pasta_valor = str(pasta_valor).strip()
                tarefas[i]['ENDERECO_PASTA'] = pasta_valor

        st.session_state.tarefas = tarefas
        st.success("Tarefas carregadas com sucesso!")

        # -------------------- Filtros --------------------
        statuses = sorted({t['status'] for t in tarefas})
        freqs    = sorted({t['frequencia'] for t in tarefas})
        sel_status = st.multiselect("Filtrar Status", statuses, default=statuses)
        sel_freq   = st.multiselect("Filtrar Frequência", freqs, default=freqs)
        busca      = st.text_input("Buscar tarefa por nome")

        filtradas = [
            t for t in tarefas
            if t['status'] in sel_status
               and t['frequencia'] in sel_freq
               and busca.lower() in t['tarefa'].lower()
        ]

        # ---------------- DataFrame & Semáforo ----------------
        df_view = pd.DataFrame(filtradas)
        cor_map = {
            "Atrasado": "#ff6961",
            "Próximo a data execução - 5 dias": "#ffd966",
            "Próximo a data execução - 2 dias": "#ffec99",
            "Próximo a data execução - 1 dias": "#fff5cc",
            "Em dia": "#b6d7a8"
        }

        def color_status(row):
            return [
                f"background-color: {cor_map.get(row['status'], 'transparent')}" if col == 'status' else ""
                for col in row.index
            ]

        st.dataframe(
            df_view.style.apply(color_status, axis=1),
            use_container_width=True,
            height=400
        )

# -----------------------------------------------------------------------------
# Página 2: Upload e Classificação de Documentos
# -----------------------------------------------------------------------------
elif menu == "📤 Upload e Classificação de Documentos":
    st.header("📤 Enviar Arquivo de Evidência")
    uploaded_file = st.file_uploader("Escolha um arquivo PDF ou Excel", type=["pdf", "xlsx"])

    if uploaded_file and st.session_state.tarefas:
        caminho_temp = os.path.join("entrada", uploaded_file.name)
        os.makedirs("entrada", exist_ok=True)
        with open(caminho_temp, "wb") as f:
            f.write(uploaded_file.getbuffer())

        from scripts.evidencias.evidencias_handler import processar_arquivo
        from scripts.monitoramento.atualizador_status import atualizar_status_de_todas_tarefas

        processar_arquivo(caminho_temp, st.session_state.tarefas)
        atualizar_status_de_todas_tarefas()  # ✅ Atualiza status após upload manual
        st.success("Arquivo processado, classificado e status atualizado com sucesso!")
        

# -----------------------------------------------------------------------------
# Página 3: Envio de Alertas
# -----------------------------------------------------------------------------
elif menu == "📧 Envio de Alertas":
    st.header("📧 Enviar Alertas por E-mail")
    if st.button("🔔 Processar Alertas Agora"):
        processar_alertas(st.session_state.tarefas)
        st.success("Processamento de alertas concluído.")

# -----------------------------------------------------------------------------
# Página 4: Chat Controle
# -----------------------------------------------------------------------------
elif menu == "🤖 Chat Controle":
    st.header("🤖 Saiba sobre as tarefas da atual planilha de controle")
    pergunta = st.text_input("Digite sua pergunta sobre as tarefas:")
    if pergunta and st.session_state.tarefas:
        from scripts.chat.agente_openai import consultar_ia
        from scripts.chat.conversor_para_contexto import gerar_contexto_tarefas
        from scripts.chat.chat_history import append_history, get_history

        contexto = gerar_contexto_tarefas(st.session_state.tarefas)
        resposta = consultar_ia(pergunta, contexto)
        st.markdown(f"**Resposta:** {resposta}")
        append_history(pergunta, resposta)

        with st.expander("Histórico recente"):
            for item in get_history()[:20]:
                st.markdown(f"**{item['timestamp']}**  \n**Q:** {item['pergunta']}  \n**A:** {item['resposta']}\n---")


# -----------------------------------------------------------------------------
# Página 5: Monitoramento (Start / Stop Watchdog)
# -----------------------------------------------------------------------------
elif menu == "🛡️ Monitoramento":
    st.header("🛡️ Controle do Watchdog")
    status = "🟢 Rodando" if st.session_state.watchdog_running else "🔴 Parado"
    st.markdown(f"**Status atual:** {status}")

    if not st.session_state.watchdog_running:
        if st.button("Iniciar Monitoramento"):
            from scripts.evidencias.observador_watchdog import start_observer
            obs = start_observer(st.session_state.tarefas)
            st.session_state.observer = obs
            st.session_state.watchdog_running = True
            st.rerun()

    else:
        if st.button("Parar Monitoramento"):
            from scripts.evidencias.observador_watchdog import stop_observer
            stop_observer(st.session_state.observer)
            st.session_state.observer = None
            st.session_state.watchdog_running = False
            st.rerun()


# -----------------------------------------------------------------------------
# Página 6: Logs
# -----------------------------------------------------------------------------
elif menu == "📜 Logs":
    st.header("📜 Visualizador de Logs")
    log_files = {
        "Evidências": "logs/evidencias.log",
        "Monitoramento": "logs/monitoramento.log",
        "Comunicação": "logs/comunicacao.log",
        "Chat": "logs/chat.log",
        "Debug Monitoramento": "logs/debug_monitoramento.log",  # ⬅️ novo
    }
    escolha = st.selectbox("Escolha o log", list(log_files.keys()))
    path = log_files[escolha]
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            conteudo = f.read()[-20000:]
        st.code(conteudo, language="text")
        st.button("🔄 Atualizar")

    else:
        st.warning("Arquivo de log não encontrado.")

# -------------------------------------------------------------------------
# Página 7: Configurações
# -------------------------------------------------------------------------
elif menu == "⚙️ Configurações":
    from scripts.config.config_handler import (
        load_destinatarios, save_destinatarios,
        load_email_cfg,   save_email_cfg
    )

    st.header("⚙️ Configurações da Aplicação")

    tabs = st.tabs(["📧 Destinatários", "✉️ Servidor SMTP"])

    with tabs[0]:
        st.write("📧 Destinatários")

    with tabs[1]:
        st.write("✉️ Configuração do Servidor SMTP")

    # ---------- Destinatários ----------
    with tabs[0]:
        st.subheader("Destinatários por tarefa")
        data_dest = load_destinatarios()
        df_dest = (
            pd.DataFrame(
                [{"tarefa": k, "emails": ", ".join(v)} for k, v in data_dest.items()]
            )
            .sort_values("tarefa")
        )

        edited_df = st.data_editor(
            df_dest,
            num_rows="dynamic",
            use_container_width=True,
        )

        if st.button("💾 Salvar destinatários"):
            novo = {}
            for _, row in edited_df.iterrows():
                tarefa = str(row["tarefa"]).strip().lower()
                emails = [e.strip() for e in str(row["emails"]).split(",") if e.strip()]
                if tarefa:
                    novo[tarefa] = emails
            save_destinatarios(novo)
            st.success("Destinatários salvos com sucesso!")

# -------------------------------------------------------------------------
# Página 8: Chat com IA Local
# -------------------------------------------------------------------------

elif menu == "💬 Chat com IA Local":
    from sentence_transformers import SentenceTransformer
    from llama_cpp import Llama
    import faiss
    import numpy as np
    import json
    import pandas as pd
    from datetime import datetime

    st.header("💬 Consulta à IA Local com Histórico")

    METADATA_PATH = "vectordb/metadata.json"
    INDEX_PATH = "vectordb/index.faiss"
    MODEL_PATH = "models/phi-2.gguf"

    if st.button("🔁 Gerar Indexação Inicial"):
        from scripts.monitoramento.indexador import executar_indexacao
        with st.spinner("Indexando documentos e criando base vetorial..."):
            executar_indexacao()
        st.success("Indexação criada com sucesso!")
        st.stop()


    if not os.path.exists(METADATA_PATH) or not os.path.exists(INDEX_PATH):
        st.warning("Execute a indexação antes de usar esta função.")
        st.stop()

    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        metadados = json.load(f)
    df = pd.DataFrame(metadados)
    df["data_documento"] = pd.to_datetime(df["data_documento"], errors="coerce")

    st.sidebar.header("🔍 Filtros")
    colabs = st.sidebar.multiselect("Colaboradores", sorted(df["colaborador"].dropna().unique()))
    tipos = st.sidebar.multiselect("Tipo de Documento", sorted(df["tipo"].dropna().unique()))
    datas = st.sidebar.date_input("Período")

    df_filtrado = df.copy()
    if colabs:
        df_filtrado = df_filtrado[df_filtrado["colaborador"].isin(colabs)]
    if tipos:
        df_filtrado = df_filtrado[df_filtrado["tipo"].isin(tipos)]
    if isinstance(datas, (list, tuple)) and len(datas) == 2:
        df_filtrado = df_filtrado[
            (df_filtrado["data_documento"] >= pd.to_datetime(datas[0])) &
            (df_filtrado["data_documento"] <= pd.to_datetime(datas[1]))
        ]

    if len(df_filtrado) == 0:
        st.warning("Nenhum documento com os filtros aplicados.")
        st.stop()

    pergunta = st.text_input("Digite sua pergunta:")

    if pergunta:
        embedder = SentenceTransformer("all-MiniLM-L6-v2")
        textos = [
            f"{row['colaborador']} – {row['tipo']}: {row['resumo_texto']}" for _, row in df_filtrado.iterrows()
        ]
        embeddings = embedder.encode(textos, convert_to_numpy=True)
        index = faiss.IndexFlatL2(embeddings.shape[1])
        index.add(embeddings)
        vetor = embedder.encode([pergunta])
        D, I = index.search(np.array(vetor), 3)

        contexto = ""
        ids = []
        for idx in I[0]:
            doc = df_filtrado.iloc[idx].to_dict()
            ids.append(doc["id"])
            contexto += f"- [{doc['id']}] {doc['colaborador']} – {doc['tipo']}: {doc['resumo_texto']}\n"

        prompt = f"""
Você é um assistente do RH. Com base nos documentos abaixo, responda de forma clara e objetiva.

DOCUMENTOS:
{contexto}

PERGUNTA:
{pergunta}

RESPOSTA:
"""
        llm = Llama(model_path=MODEL_PATH, n_ctx=2048, n_threads=4, verbose=False)
        resposta = llm(prompt=prompt, max_tokens=500, stop=["\n\n"])

        resposta_texto = ""
        if "choices" in resposta and resposta["choices"]:
            resposta_texto = resposta["choices"][0]["text"].strip()

            st.subheader("🤖 Resposta")
            if resposta_texto and resposta_texto not in ["-", "N/A"]:
                st.write(resposta_texto)
            else:
                st.info("⚠️ A IA local respondeu com: '-' (sem conteúdo relevante).")
        else:
            st.warning("❌ Nenhuma resposta foi gerada pelo modelo local.")

        with open("logs/chat_ia_local.jsonl", "a", encoding="utf-8") as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "pergunta_usuario": pergunta,
                "resposta_ia": resposta_texto,
                "documentos_usados": ids,
                "filtros_aplicados": {
                    "colaborador": colabs,
                    "tipo": tipos,
                    "periodo": [str(datas[0]), str(datas[1])] if isinstance(datas, (list, tuple)) and len(datas) == 2 else None
                }
            }, f)
            f.write("\n")

# -------------------------------------------------------------------------
# Página 9: Reprocessar Evidências
# -------------------------------------------------------------------------

elif menu == "🔁 Reprocessar Evidências":
    import json
    from scripts.monitoramento.interpretador_ia import interpretar_com_ia

    from scripts.evidencias.evidencias_handler import salvar_evidencia_json

    st.header("🔁 Reprocessamento Manual de Evidências")

    path = "vectordb/metadata.json"
    if not os.path.exists(path):
        st.warning("Execute a indexação antes de usar esta função.")
        st.stop()

    with open(path, "r", encoding="utf-8") as f:
        dados = json.load(f)

    pendentes = [ev for ev in dados if ev.get("precisa_reprocessar")]
    if not pendentes:
        st.success("Nenhuma evidência pendente de reprocessamento.")
        st.stop()

    for ev in pendentes:
        with st.expander(f"{ev['id']} - {ev['tipo']} - {ev['colaborador']}"):
            st.markdown(f"**Arquivo:** {ev['origem_arquivo']}")
            st.text_area("Conteúdo", value=ev["texto_original"][:1000], height=200)

            if st.button(f"Reprocessar {ev['id']}"):
                resposta = interpretar_com_ia(ev["texto_original"], [ev["tipo"]])
                salvar_evidencia_json(resposta, ev["texto_original"], ev["origem_arquivo"])
                st.success("Documento reprocessado com sucesso.")

# -------------------------------------------------------------------------
# Página 10: Exportar Histórico
# -------------------------------------------------------------------------

elif menu == "📤 Exportar Histórico":
    import pandas as pd
    from datetime import datetime

    st.header("📤 Exportar Histórico de Evidências")

    path = "vectordb/metadata.json"
    if not os.path.exists(path):
        st.warning("Execute a indexação antes de usar esta função.")
        st.stop()

    with open(path, "r", encoding="utf-8") as f:
        dados = json.load(f)

    df = pd.DataFrame(dados)
    df["data_documento"] = pd.to_datetime(df["data_documento"], errors="coerce")

    st.sidebar.header("Filtros de Exportação")
    colabs = st.sidebar.multiselect("Colaboradores", sorted(df["colaborador"].dropna().unique()))
    tipos = st.sidebar.multiselect("Tipo", sorted(df["tipo"].dropna().unique()))
    datas = st.sidebar.date_input("Período")

    df_filtrado = df.copy()
    if colabs:
        df_filtrado = df_filtrado[df_filtrado["colaborador"].isin(colabs)]
    if tipos:
        df_filtrado = df_filtrado[df_filtrado["tipo"].isin(tipos)]
    if isinstance(datas, (list, tuple)) and len(datas) == 2:
        df_filtrado = df_filtrado[(df_filtrado["data_documento"] >= pd.to_datetime(datas[0])) &
                                  (df_filtrado["data_documento"] <= pd.to_datetime(datas[1]))]

    st.write(f"Registros encontrados: {len(df_filtrado)}")

    formato = st.selectbox("Formato", ["Excel (.xlsx)", "CSV (.csv)"])
    if st.button("📥 Exportar"):
        nome = f"historico_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        if formato.startswith("Excel"):
            caminho = f"{nome}.xlsx"
            df_filtrado.to_excel(caminho, index=False)
        else:
            caminho = f"{nome}.csv"
            df_filtrado.to_csv(caminho, index=False)
        with open(caminho, "rb") as f:
            st.download_button("📎 Baixar Arquivo", f, file_name=caminho)


# ... (código existente do app.py acima)

# -------------------------------------------------------------------------
# Integração: Chat Documentos
# -------------------------------------------------------------------------
elif menu == "💬 Chat Documentos":
    from sentence_transformers import SentenceTransformer
    from scripts.agente_openai import consultar_ia
    import json
    from datetime import datetime

    METADATA_PATH = "vectordb/metadata.json"
    st.title("💬 Consulta com IA via OpenAI")

    if not os.path.exists(METADATA_PATH):
        st.warning("Arquivo de metadados não encontrado. Rode a indexação primeiro.")
        st.stop()

    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        metadados = json.load(f)
    df = pd.DataFrame(metadados)
    df['data_documento'] = pd.to_datetime(df['data_documento'], errors='coerce')

    st.sidebar.header("🔍 Filtros")
    colabs = st.sidebar.multiselect("Colaboradores", sorted(df['colaborador'].dropna().unique()))
    tipos = st.sidebar.multiselect("Tipo de Documento", sorted(df['tipo'].dropna().unique()))
    datas = st.sidebar.date_input("Período", [])

    df_filtrado = df.copy()
    if colabs:
        df_filtrado = df_filtrado[df_filtrado['colaborador'].isin(colabs)]
    if tipos:
        df_filtrado = df_filtrado[df_filtrado['tipo'].isin(tipos)]
    if isinstance(datas, (list, tuple)) and len(datas) == 2:
        df_filtrado = df_filtrado[
            (df_filtrado['data_documento'] >= pd.to_datetime(datas[0])) &
            (df_filtrado['data_documento'] <= pd.to_datetime(datas[1]))
        ]

    if len(df_filtrado) == 0:
        st.warning("Nenhum documento com os filtros aplicados.")
        st.stop()

    pergunta = st.text_input("Digite sua pergunta:")

    if pergunta:
        contexto = ""
        ids = []
        for _, row in df_filtrado.iterrows():
            trecho = f"[ID: {row['id']}]\nColaborador: {row.get('colaborador')}\nTipo: {row.get('tipo')}\nData Documento: {row.get('data_documento')}\nResumo: {row.get('resumo_texto')}\nTexto Original:{row.get('texto_original', '')[:2000]}"
            contexto += trecho + "\n\n"
            ids.append(row.get("id"))

        resposta = consultar_ia(pergunta, contexto)
        st.subheader("🤖 Resposta")
        st.write(resposta)

        if isinstance(datas, (list, tuple)) and len(datas) == 2:
            periodo = [str(datas[0]), str(datas[1])]
        else:
            periodo = None

        with open("logs/chat_ia_openai.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "timestamp": datetime.now().isoformat(),
                "pergunta_usuario": pergunta,
                "resposta_ia": resposta,
                "documentos_usados": ids,
                "filtros_aplicados": {
                    "colaborador": colabs,
                    "tipo": tipos,
                    "periodo": periodo
                }
            }, ensure_ascii=False) + "\n")


# -------------------------------------------------------------------------
# Integração: Histórico de Documentos
# -------------------------------------------------------------------------
elif menu == "⚙️ Histórico de Documentos":
    from datetime import datetime

    METADATA_PATH = "vectordb/metadata.json"
    st.title("📁 Histórico de Documentos Lidos")

    if not os.path.exists(METADATA_PATH):
        st.warning("Arquivo de metadados não encontrado.")
        st.stop()

    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        metadados = json.load(f)
    df = pd.DataFrame(metadados)
    df['data_documento'] = pd.to_datetime(df['data_documento'], errors='coerce')

    colabs = st.sidebar.multiselect("Colaboradores", sorted(df['colaborador'].dropna().unique()))
    tipos = st.sidebar.multiselect("Tipo de Documento", sorted(df['tipo'].dropna().unique()))
    datas = st.sidebar.date_input("Período")

    if colabs:
        df = df[df['colaborador'].isin(colabs)]
    if tipos:
        df = df[df['tipo'].isin(tipos)]
    if isinstance(datas, (list, tuple)) and len(datas) == 2:
        df = df[(df['data_documento'] >= pd.to_datetime(datas[0])) & (df['data_documento'] <= pd.to_datetime(datas[1]))]

    st.info(f"Registros encontrados: {len(df)}")
    st.dataframe(df, use_container_width=True)

    if st.button("📥 Exportar para Excel"):
        nome = f"historico_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        df.to_excel(nome, index=False)
        with open(nome, "rb") as f:
            st.download_button("📥 Baixar", f, file_name=nome)

# -------------------------------------------------------------------------
# Integração: Indexação Manual
# -------------------------------------------------------------------------
elif menu == "Indexação Manual":
    from scripts.indexador_llm_local import indexar_evidencias
    st.title("📌 Indexar novamente os documentos")
    if st.button("Executar indexação agora"):
        with st.spinner("Indexando documentos..."):
            indexar_evidencias()
        st.success("Indexação concluída com sucesso.")

# -------------------------------------------------------------------------
# Integração: Verificar Arquivos
# -------------------------------------------------------------------------
elif menu == "Verificar Arquivos":
    from scripts.monitoramento.leitor_planilha import carregar_planilha
    from scripts.monitoramento.tarefas_handler import gerar_lista_de_tarefas
    from scripts.evidencias.evidencias_handler import json_ja_existente, processar_arquivo

    st.title("📂 Verificar arquivos ainda não processados")
    if not os.path.exists("CONTROLE ENTREGAVEIS.xlsx"):
        st.warning("Planilha de tarefas não encontrada.")
        st.stop()

    df_plan = carregar_planilha("CONTROLE ENTREGAVEIS.xlsx")
    tarefas = gerar_lista_de_tarefas(df_plan)
    arquivos_novos = []

    for tarefa in tarefas:
        pasta = tarefa.get("ENDERECO_PASTA") or tarefa.get("endereco_pasta")
        
        # Trata valores NaN antes de usar os.path.exists()
        if pd.isna(pasta):
            pasta = ""
        elif pasta:
            pasta = str(pasta).strip()
        else:
            pasta = ""
            
        if not pasta or not os.path.exists(pasta):
            continue
        for nome in os.listdir(pasta):
            caminho = os.path.join(pasta, nome)
            if os.path.isfile(caminho) and not json_ja_existente(caminho):
                arquivos_novos.append(caminho)

    st.info(f"🔍 {len(arquivos_novos)} arquivos não processados detectados.")
    if arquivos_novos:
        for caminho in arquivos_novos:
            st.markdown(f"- {caminho}")
        if st.button("🚀 Processar todos agora"):
            with st.spinner("Processando..."):
                for caminho in arquivos_novos:
                    processar_arquivo(caminho, tarefas)
            st.success("✅ Todos os arquivos foram processados com sucesso!")
    else:
        st.success("🎉 Nenhum arquivo pendente de processamento encontrado.")


    # ---------- Config SMTP ----------
    with tabs[1]:
        st.subheader("Parâmetros do servidor de e-mail (SMTP)")
        cfg = load_email_cfg()

        col1, col2 = st.columns(2)
        host = col1.text_input("Host SMTP", value=cfg.get("host", ""))
        port = col2.number_input("Porta", value=int(cfg.get("port", 587)), step=1)
        usuario = st.text_input("E-mail Remetente (from)", value=cfg.get("from", ""))
        senha = st.text_input("Senha / Token", value=cfg.get("password", ""), type="password")

        if st.button("💾 Salvar SMTP"):
            save_email_cfg({"host": host, "port": int(port), "from": usuario, "password": senha})
            st.success("Parâmetros SMTP salvos!")
