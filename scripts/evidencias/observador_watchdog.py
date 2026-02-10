import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import time
from .evidencias_handler import processar_arquivo
from .log_eventos import log_evento
from scripts.monitoramento.atualizador_status import atualizar_status_de_todas_tarefas
import streamlit as st


# === NOVAS FUNÇÕES PARA CONTROLE EXTERNO (front-end) ===
_observers_ativos: list[Observer] = []

# abaixo de _observers_ativos
_pastas_registradas: set[str] = set()



def start_observer(tarefas: list) -> Observer:
    """Cria e inicia um Observer (não bloqueante) e devolve a instância."""
    observer = Observer()
    _configurar_observer(observer, tarefas)
    observer.start()
    _observers_ativos.append(observer)
    return observer

def stop_observer(observer: Observer | None = None):
    """Interrompe o observer informado (ou todos se None)."""
    alvo = [observer] if observer else list(_observers_ativos)
    for ob in alvo:
        try:
            ob.stop()
            ob.join(timeout=5)
        except Exception:
            pass
        if ob in _observers_ativos:
            _observers_ativos.remove(ob)

def refresh_observer(tarefas: list):
    # Usa o primeiro observer ativo (ou cria um se nenhum existir)
    if not _observers_ativos:
        ob = start_observer(tarefas)  # já adiciona e inicia
        return ob

    ob = _observers_ativos[0]
    _configurar_observer(ob, tarefas)  # agenda só as novas
    return ob


# -------------------------------------------------------

def _configurar_observer(observer: Observer, tarefas: list):
    pastas_observadas = set()

    for tarefa in tarefas:
        pasta = tarefa.get("ENDERECO_PASTA") or tarefa.get("endereco_pasta")

        # -------- NORMALIZAÇÃO ROBUSTA --------
        if pasta is None:
            continue

        # Converte qualquer valor para string
        pasta = str(pasta).strip()

        # Ignora valores inválidos
        if not pasta or pasta.lower() in ("nan", "none", ""):
            log_evento("erro", f"ENDERECO_PASTA inválido na tarefa: {tarefa.get('tarefa')}")
            continue
        # --------------------------------------

        if os.path.exists(pasta):
            if pasta not in pastas_observadas and pasta not in _pastas_registradas:
                observer.schedule(ObservadorPastas(tarefas), path=pasta, recursive=False)
                pastas_observadas.add(pasta)
                _pastas_registradas.add(pasta)
                log_evento("init", f"Monitorando pasta: {pasta}")
        else:
            log_evento("erro", f"Pasta inexistente: {pasta}")



class ObservadorPastas(FileSystemEventHandler):
    def __init__(self, tarefas):
        self.tarefas = tarefas

    def on_created(self, event):
        import streamlit as st
        if not self._arquivo_valido(event):
            log_evento("ignorado", f"Arquivo ignorado (criado): {event.src_path}")
            return

        log_evento("watchdog", f"Arquivo criado detectado: {event.src_path}")
        self._aguardar_arquivo_estavel(event.src_path)

        tarefas_ativas = st.session_state.get("tarefas", self.tarefas)

        # Processa novo arquivo
        processar_arquivo(event.src_path, tarefas_ativas)

        # 🔁 Atualiza planilha e estado
        from scripts.monitoramento.atualizador_status import atualizar_status_de_todas_tarefas
        atualizar_status_de_todas_tarefas()

        # 🔄 Recarrega planilha atualizada e reatualiza sessão Streamlit
        from scripts.monitoramento.leitor_planilha import carregar_planilha
        from scripts.monitoramento.tarefas_handler import gerar_lista_de_tarefas

        df = carregar_planilha("CONTROLE ENTREGAVEIS.xlsx")
        novas_tarefas = gerar_lista_de_tarefas(df)
        st.session_state.tarefas = novas_tarefas

        log_evento("ui", f"UI e planilha sincronizadas após {event.src_path}")


    def _arquivo_valido(self, event) -> bool:
        nome = os.path.basename(event.src_path).lower()
        return (
            not event.is_directory
            and not nome.startswith('~')
            and not nome.endswith('.tmp')
            and not nome.endswith('.part')
        )

    def _aguardar_arquivo_estavel(self, caminho: str, tentativas: int = 5, intervalo: float = 1.0):
        """Aguarda até o arquivo parar de crescer (sinal de que terminou de salvar)."""
        tamanho_anterior = -1
        for _ in range(tentativas):
            try:
                tamanho_atual = os.path.getsize(caminho)
                if tamanho_atual == tamanho_anterior:
                    return
                tamanho_anterior = tamanho_atual
            except Exception:
                pass
            time.sleep(intervalo)

def iniciar_monitoramento(tarefas: list):
    observer = Observer()
    pastas_observadas = set()

    for tarefa in tarefas:
        pasta = tarefa.get('ENDERECO_PASTA') or tarefa.get('endereco_pasta')

        # 🔧 Normaliza entrada para evitar erros
        # Converte float, NaN, None etc. para string limpa
        if pasta is None:
            continue

        pasta = str(pasta).strip()

        # Ignora valores inválidos
        if not pasta or pasta.lower() in ("nan", "none", ""):
            log_evento("erro", f" ENDERECO_PASTA inválido na tarefa: {tarefa.get('tarefa')}")
            continue

        # Valida diretório
        if os.path.exists(pasta):
            log_evento("init", f"Monitorando pasta: {pasta}")

            # 🔍 Varredura inicial
            try:
                for arquivo in os.listdir(pasta):
                    caminho_arquivo = os.path.join(pasta, arquivo)
                    if os.path.isfile(caminho_arquivo):
                        log_evento("inicial", f"Arquivo já presente: {caminho_arquivo}")
                        processar_arquivo(caminho_arquivo, tarefas)
            except Exception as e:
                log_evento("erro", f"Falha ao listar arquivos em {pasta}: {e}")
                continue

            # Inicia o watchdog para essa pasta
            if pasta not in pastas_observadas:
                observer.schedule(ObservadorPastas(tarefas), path=pasta, recursive=False)
                pastas_observadas.add(pasta)

        else:
            log_evento("erro", f"Pasta inexistente ou não acessível: {pasta}")

    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

