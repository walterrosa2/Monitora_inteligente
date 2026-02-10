# scripts/monitoramento/atualizador_planilha.py
import os
from typing import List, Dict, Any

import pandas as pd


def _normalize_task_name(value: Any) -> str:
    """
    Normaliza o nome da tarefa para comparação segura.
    """
    if value is None:
        return ""
    return str(value).strip().lower()


def _ensure_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Garante a existência das colunas necessárias na planilha.
    Mantém compatibilidade com versões anteriores (EVIDENCIA (S/N)).
    """
    # STATUS
    if "STATUS" not in df.columns:
        df["STATUS"] = ""

    # Indicador de evidência encontrada (S/N)
    if "EVIDENCIA (S/N)" not in df.columns:
        df["EVIDENCIA (S/N)"] = ""

    # Caminho/arquivo da evidência
    if "ARQUIVO_EVIDENCIA" not in df.columns:
        df["ARQUIVO_EVIDENCIA"] = ""

    return df


def _bool_to_sn(value: Any) -> str:
    """
    Converte valores booleanos/verdadeiro para 'S' ou 'N'.
    """
    if isinstance(value, str):
        val = value.strip().lower()
        if val in {"s", "sim", "y", "yes", "true", "1"}:
            return "S"
        return "N"
    return "S" if bool(value) else "N"


def atualizar_status_planilha(caminho: str, tarefas: List[Dict[str, Any]], sheet_name: str = "Planilha1") -> bool:
    """
    Atualiza a planilha Excel com STATUS, EVIDENCIA (S/N) e ARQUIVO_EVIDENCIA
    com base na lista de tarefas calculadas pelo pipeline.

    Parâmetros
    ----------
    caminho : str
        Caminho do arquivo Excel da planilha de controle.
    tarefas : List[Dict[str, Any]]
        Lista de dicionários com chaves no padrão:
            - 'tarefa' (str)
            - 'status' (str)
            - 'evidencia_encontrada' (bool | str)
            - 'arquivo_evidencia' (str | None)
        Demais chaves são ignoradas por esta função.
    sheet_name : str
        Nome da aba onde os dados estão (padrão 'Planilha1').

    Retorna
    -------
    bool
        True se a planilha for atualizada com sucesso, False caso contrário.
    """
    if not os.path.exists(caminho):
        print(f"❌ Planilha não encontrada: {caminho}")
        return False

    try:
        # Leitura
        df = pd.read_excel(caminho, sheet_name=sheet_name)
        df = _ensure_columns(df)

        # Mapa de tarefas para busca O(1)
        mapa_tarefas = { _normalize_task_name(t.get("tarefa")): t for t in tarefas }

        # Atualização linha a linha
        for i, row in df.iterrows():
            nome_tarefa_planilha = _normalize_task_name(row.get("TAREFA"))
            if not nome_tarefa_planilha:
                continue

            tarefa_info = mapa_tarefas.get(nome_tarefa_planilha)
            if not tarefa_info:
                continue

            # STATUS
            if "status" in tarefa_info:
                df.at[i, "STATUS"] = tarefa_info.get("status", "")

            # EVIDENCIA (S/N)
            ev_encontrada = tarefa_info.get("evidencia_encontrada", "")
            df.at[i, "EVIDENCIA (S/N)"] = _bool_to_sn(ev_encontrada)

            # ARQUIVO_EVIDENCIA (garante dtype string)
            caminho_ev = tarefa_info.get("arquivo_evidencia") or ""
            if not isinstance(caminho_ev, str):
                caminho_ev = str(caminho_ev) if caminho_ev is not None else ""

            # Corrige dtype da coluna antes de atribuir
            df["ARQUIVO_EVIDENCIA"] = df["ARQUIVO_EVIDENCIA"].astype(str)
            df.at[i, "ARQUIVO_EVIDENCIA"] = caminho_ev

        # Escrita
        # Observação: pandas sobrescreve a planilha inteira por padrão.
        # Para preservar múltiplas abas, use ExcelWriter(mode="a", if_sheet_exists="replace").
        with pd.ExcelWriter(caminho, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
            df.to_excel(writer, index=False, sheet_name=sheet_name)

        print(f"✅ Planilha atualizada: {caminho}")
        return True

    except Exception as e:
        print(f"❌ Erro ao atualizar planilha: {e}")
        return False
