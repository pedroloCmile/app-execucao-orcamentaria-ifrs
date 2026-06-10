# =============================================================================
# Integração com Google Sheets
#
# Centraliza todas as operações de leitura e escrita utilizadas pelo sistema.
# Alterações na estrutura da planilha ou na forma de armazenamento devem ser realizadas neste módulo.
# =============================================================================

import gspread
import pandas as pd
from google.oauth2.service_account import Credentials


CREDENTIALS_FILE = "credentials-dash-ifrs.json"
SPREADSHEET_ID   = "1kpwubw1XdvPoaScLwAM1dCOXPmQhhU1zWH6JgFfaPfU"

SCOPES = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]

# Abas utilizadas pelo sistema 
ABA_DADOS       = "dados_processados"
ABA_UPLOADS_LOG = "uploads_log"
ABA_LOGS_ERROS  = "logs_erros"
ABA_CONFIG      = "config"


def conectar() -> gspread.Spreadsheet:
    
    # Retorna uma conexão autenticada com a planilha.

    # Prioriza credenciais armazenadas nos Secrets do Streamlit. Em ambiente local utiliza o arquivo JSON configurado.

    import os

    try:
        import streamlit as st
        if hasattr(st, "secrets") and "gcp_service_account" in st.secrets:
            creds = Credentials.from_service_account_info(
                dict(st.secrets["gcp_service_account"]),
                scopes=SCOPES,
            )
            client = gspread.authorize(creds)
            return client.open_by_key(SPREADSHEET_ID)
    except Exception:
        pass

    if not os.path.exists(CREDENTIALS_FILE):
        raise FileNotFoundError(
            f"Arquivo de credenciais '{CREDENTIALS_FILE}' não encontrado. "
            "Configure os Secrets no Streamlit Cloud ou adicione o arquivo localmente."
        )

    creds  = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPES)
    client = gspread.authorize(creds)
    return client.open_by_key(SPREADSHEET_ID)


def salvar_dados_processados(
        df: pd.DataFrame,
        mes: str,
        ano: int,
        upload_id: str
    ) -> None:

        sh = conectar()
        aba = sh.worksheet(ABA_DADOS)

        dados_existentes = aba.get_all_records(
            value_render_option="UNFORMATTED_VALUE"
        )

        df_export = df.copy()

        df_export["upload_id"] = upload_id

        for col in ["valor_empenhado", "valor_liquidado", "valor_pago"]:
            df_export[col] = pd.to_numeric(df_export[col], errors="coerce").round(2)

        if dados_existentes:

            df_existente = pd.DataFrame(dados_existentes)

            # Remove upload antigo do mesmo mês/ano, mantendo apenas a versão mais recente 
            # do relatório para o mês/ano informado.

            df_existente = df_existente[
                ~(
                    (df_existente["mes"] == mes) &
                    (df_existente["ano"].astype(str) == str(ano))
                )
            ]

            df_final = pd.concat(
                [df_existente, df_export],
                ignore_index=True
            )

        else:

            df_final = df_export

        aba.clear()
        aba.update([df_final.columns.tolist()] + df_final.values.tolist())


def salvar_log_upload(
        upload_id: str,
        data_upload: str,
        nome_arquivo: str,
        mes: str,
        ano: int,
        total_linhas: int,
        nao_mapeadas: int
    ) -> None:

        sh = conectar()
        aba = sh.worksheet(ABA_UPLOADS_LOG)

        CABECALHO = [
            "upload_id",
            "data_upload",
            "nome_arquivo",
            "mes",
            "ano",
            "total_linhas",
            "nao_mapeadas"
        ]

        dados = aba.get_all_values()

        if not dados:
            registros = []
        else:
            registros = dados[1:]

        # Remove upload antigo do mesmo mês/ano
        registros = [
            r for r in registros
            if not (
                len(r) >= 5 and
                str(r[3]).strip() == str(mes) and
                str(r[4]).strip() == str(ano)
            )
        ]

        # Adiciona novo upload
        registros.append([
            upload_id,
            data_upload,
            nome_arquivo,
            mes,
            ano,
            total_linhas,
            nao_mapeadas
        ])

        aba.clear()

        aba.update([CABECALHO] + registros)

def salvar_erros(
    df_erros: pd.DataFrame,
    mes: str,
    ano: int
) -> None:

    if df_erros.empty:
        return

    sh = conectar()
    aba = sh.worksheet(ABA_LOGS_ERROS)

    dados_existentes = aba.get_all_records(
        value_render_option="UNFORMATTED_VALUE"
    )

    if dados_existentes:

        df_existente = pd.DataFrame(dados_existentes)

        # Remove erros antigos do mesmo mês/ano
        df_existente = df_existente[
            ~(
                (df_existente["mes"] == mes)
                &
                (df_existente["ano"].astype(str) == str(ano))
            )
        ]

        df_final = pd.concat(
            [df_existente, df_erros],
            ignore_index=True
        )

    else:

        df_final = df_erros

    aba.clear()

    aba.update(
        [df_final.columns.tolist()]
        + df_final.values.tolist()
    )


def carregar_dados_processados() -> pd.DataFrame:

        sh    = conectar()
        aba   = sh.worksheet(ABA_DADOS)
        dados = aba.get_all_records(value_render_option="UNFORMATTED_VALUE")

        if not dados:
            return pd.DataFrame()

        df = pd.DataFrame(dados)
        df["valor_empenhado"] = pd.to_numeric(df["valor_empenhado"], errors="coerce").fillna(0)
        df["valor_liquidado"] = pd.to_numeric(df["valor_liquidado"], errors="coerce").fillna(0)
        df["ano"] = pd.to_numeric(df["ano"], errors="coerce").fillna(0).astype(int)

        if "valor_pago" in df.columns:
            df["valor_pago"] = pd.to_numeric(df["valor_pago"], errors="coerce").fillna(0)
        else:
            df["valor_pago"] = 0

        return df


def carregar_log_uploads() -> pd.DataFrame:

        CABECALHO = [
            "upload_id",
            "data_upload",
            "nome_arquivo",
            "mes",
            "ano",
            "total_linhas",
            "nao_mapeadas"
        ]

        try:
            sh = conectar()
            aba = sh.worksheet(ABA_UPLOADS_LOG)

            dados = aba.get_all_values()

            if not dados:
                aba.append_row(CABECALHO)
                return pd.DataFrame(columns=CABECALHO)

            primeira_linha = [str(v).strip().lower() for v in dados[0]]

            if "upload_id" in primeira_linha:

                # Verifica se a aba já possui o cabeçalho esperado.

                registros = [
                    r for r in dados[1:]
                    if any(str(v).strip() for v in r)
                ]

                if not registros:
                    return pd.DataFrame(columns=CABECALHO)

                df = pd.DataFrame(registros)

                df = df.iloc[:, :7]
                df.columns = CABECALHO

                df = df.iloc[::-1].reset_index(drop=True)

                return df

            aba.clear()
            aba.append_row(CABECALHO)

            return pd.DataFrame(columns=CABECALHO)

        except Exception as e:
            raise Exception(f"Erro ao carregar uploads: {e}")

def excluir_dados_upload(upload_id: str) -> None:
        sh = conectar()
        aba = sh.worksheet(ABA_DADOS)

        dados = aba.get_all_records(
            value_render_option="UNFORMATTED_VALUE"
        )

        if not dados:
            return

        df = pd.DataFrame(dados)

        df = df[df["upload_id"].astype(str) != str(upload_id)]

        cabecalho = list(df.columns)

        aba.clear()

        if df.empty:
            aba.update([cabecalho])
        else:
            aba.update([df.columns.tolist()] + df.values.tolist())


def excluir_log_upload(upload_id: str) -> None:
        sh = conectar()
        aba = sh.worksheet(ABA_UPLOADS_LOG)

        dados = aba.get_all_values()

        if not dados:
            return

        cabecalho = dados[0]

        registros = [
            r for r in dados[1:]
            if not (
                len(r) >= 1 and
                str(r[0]).strip() == str(upload_id)
            )
        ]

        aba.clear()
        aba.update([cabecalho] + registros)