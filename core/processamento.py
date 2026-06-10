# =============================================================================
# Processamento do Relatório Mensal de Empenho.

# Este arquivo é o responsável por ler, limpar e classificar o .xlsx do SIAFI e, 
# por fim, retornar um DataFrame tratado e classificado conforme o mapeamento.
# =============================================================================

import pandas as pd
from core.mapeamento import get_mapeamento_por_pi_nd


ACOES = {
    "20RG": "Investimento",
    "20RL": "Funcionamento e Aquisição de Livros",
    "21IH": "AEE — Atendimento Educacional Especializado",
    "21IV": "Apoio à Alimentação do Estudante",
    "2994": "Assistência",
    "4572": "Capacitação",
    "21B3": "Ensino, Pesquisa e Extensão",
}

CATEGORIAS_PI = {
    "01": "Gestão Administrativa",
    "15": "Emendas",
    "19": "Ensino",
    "20": "Pesquisa",
    "21": "Extensão",
    "22": "Educação a Distância",
    "23": "Assistência",
    "35": "Tecnologia e Inovação — TI",
    "41": "Obras — Construção",
    "42": "Obras — Ampliação",
    "43": "Obras — Reforma",
    "56": "Formação e Capacitação",
    "57": "Eventos",
    "60": "Aquisições — Material, Mobiliário e Equipamentos",
    "62": "Veículos",
    "95": "Acervo Bibliográfico",
}

PUBLICOS_PI = {
    "I": "Educação Integral",
    "E": "Educação Especial / Acessibilidade",
    "R": "Vulnerabilidade Social",
}



def extrair_info_pi(pi: str) -> dict:

# Extrai informações estruturadas do código PI no formato deste exemplo: L20RLP3500I.

    pi = str(pi).strip()

    if not pi.startswith("L") or len(pi) < 10:
        return {
            "acao_cod":       "—",
            "acao_desc":      "Não identificado",
            "categoria_cod":  "—",
            "categoria_desc": "Não identificado",
            "publico_cod":    "—",
            "publico_desc":   "Não identificado",
        }

    acao_cod      = pi[1:5]
    categoria_cod = pi[6:8]
    publico_cod   = pi[-1]

    return {
        "acao_cod":       acao_cod,
        "acao_desc":      ACOES.get(acao_cod, f"Ação {acao_cod}"),
        "categoria_cod":  categoria_cod,
        "categoria_desc": CATEGORIAS_PI.get(categoria_cod, f"Categoria {categoria_cod}"),
        "publico_cod":    publico_cod,
        "publico_desc":   PUBLICOS_PI.get(publico_cod, f"Público {publico_cod}"),
    }



def detectar_mes_relatorio(df: pd.DataFrame) -> str | None:

# Detecção automática do mês do relatório a partir da linha 3 do arquivo, onde, geralmente, consta o nome do mês.


    meses_validos = [
        "JANEIRO", "FEVEREIRO", "MARÇO", "ABRIL",
        "MAIO", "JUNHO", "JULHO", "AGOSTO",
        "SETEMBRO", "OUTUBRO", "NOVEMBRO", "DEZEMBRO"
    ]

    meses_formatados = {
        "JANEIRO": "Janeiro", "FEVEREIRO": "Fevereiro",
        "MARÇO": "Março", "ABRIL": "Abril",
        "MAIO": "Maio", "JUNHO": "Junho",
        "JULHO": "Julho", "AGOSTO": "Agosto",
        "SETEMBRO": "Setembro", "OUTUBRO": "Outubro",
        "NOVEMBRO": "Novembro", "DEZEMBRO": "Dezembro"
    }

    try:
        linha3 = df.iloc[2, :].tolist()
        for valor in linha3:
            if valor and str(valor).strip().upper() in meses_validos:
                return meses_formatados[str(valor).strip().upper()]
    except IndexError:
        pass

    return None



def ler_relatorio(arquivo) -> pd.DataFrame:

    try:
        nome = arquivo.name if hasattr(arquivo, "name") else str(arquivo)
        engine = "xlrd" if nome.endswith(".xls") else "openpyxl"

        return pd.read_excel(
            arquivo,
            header=None,
            engine=engine
        )

    except Exception:
        raise ValueError(
            "Não foi possível ler o arquivo enviado. Verifique se ele está no formato .xls/.xlsx ou se não está corrompido."
        )


def validar_estrutura(df: pd.DataFrame) -> tuple[bool, str]:

    if df.empty:
        return False, (
            "O arquivo enviado está vazio."
        )

    if df.shape[1] < 10:
        return False, (
            "O arquivo possui menos colunas do que o esperado para o Relatório Mensal de Execução Orçamentária."
        )

    if df.shape[0] < 5:
        return False, (
            "O arquivo possui poucas linhas. Verifique se o relatório foi exportado corretamente."
        )

    cabecalho_teste = " ".join(
    df.iloc[:5, :10]
    .astype(str)
    .fillna("")
    .values
    .flatten()
).upper()

    campos_esperados = [
        "PI",
        "ND",
    ]

    encontrados = sum(
        campo in cabecalho_teste
        for campo in campos_esperados
    )

    if encontrados < 2:
        return False, (
            "O arquivo enviado não possui a estrutura esperada para o Relatório Mensal de Execução Orçamentária."
        )

    try:

        df_teste = df.iloc[4:, :10].copy()

        df_teste.columns = [
            "pi",
            "pi_descricao",
            "nd_codigo",
            "nd_descricao",
            "subitem",
            "subitem_descricao",
            "observacao",
            "valor_empenhado",
            "valor_liquidado",
            "valor_pago",
        ]

        df_teste = df_teste.dropna(how="all")

    except Exception:
        return False, (
            "Não foi possível interpretar a estrutura do arquivo. Verifique se o relatório foi exportado corretamente."
        )

    valores_financeiros = pd.concat([
        pd.to_numeric(df_teste["valor_empenhado"], errors="coerce"),
        pd.to_numeric(df_teste["valor_liquidado"], errors="coerce")
    ]).dropna()

    if valores_financeiros.empty:
        return False, (
            "Não foi possível identificar os valores financeiros do relatório."
        )

    return True, "Arquivo válido."

def identificar_linhas_dados(df: pd.DataFrame) -> pd.DataFrame:

    df_dados = df.iloc[4:, :10].copy()
    df_dados.columns = [
        "pi",
        "pi_descricao",
        "nd_codigo",
        "nd_descricao",
        "subitem",
        "subitem_descricao",
        "observacao",
        "valor_empenhado",
        "valor_liquidado",
        "valor_pago",
    ]
    df_dados = df_dados.reset_index(drop=True)
    return df_dados


def limpar_dados(df: pd.DataFrame) -> pd.DataFrame:

    df = df.dropna(how="all") 
    df = df[df["nd_codigo"].notna()] 

    df["nd_codigo"] = df["nd_codigo"].astype(str).str.strip().str.replace(".0", "", regex=False)
    df["subitem"]   = df["subitem"].astype(str).str.strip().str.replace(".0", "", regex=False)
    df["pi"]        = df["pi"].astype(str).str.strip()
    df["observacao"] = df["observacao"].fillna("").astype(str).str.strip()

    df["valor_empenhado"] = pd.to_numeric(df["valor_empenhado"], errors="coerce").fillna(0)
    df["valor_liquidado"] = pd.to_numeric(df["valor_liquidado"], errors="coerce").fillna(0)
    df["valor_pago"]      = pd.to_numeric(df["valor_pago"],      errors="coerce").fillna(0)

    df["nd_descricao"]      = df["nd_descricao"].astype(str).str.strip()
    df["subitem_descricao"] = df["subitem_descricao"].astype(str).str.strip()
    df["pi_descricao"]      = df["pi_descricao"].astype(str).str.strip()

    info_pi = df["pi"].apply(extrair_info_pi)
    df["acao_cod"]       = info_pi.apply(lambda x: x["acao_cod"])
    df["acao_desc"]      = info_pi.apply(lambda x: x["acao_desc"])
    df["categoria_cod"]  = info_pi.apply(lambda x: x["categoria_cod"])
    df["categoria_desc"] = info_pi.apply(lambda x: x["categoria_desc"])
    df["publico_cod"]    = info_pi.apply(lambda x: x["publico_cod"])
    df["publico_desc"]   = info_pi.apply(lambda x: x["publico_desc"])

    return df


def classificar_despesas(df: pd.DataFrame) -> pd.DataFrame:

# Aplica o mapeamento PI + ND para relacionar cada despesa ao objetivo estratégico correspondente.

    objetivos  = []
    categorias = []

    for _, row in df.iterrows():
        resultado = get_mapeamento_por_pi_nd(
            pi=row["pi"],
            nd=row["nd_codigo"],
            observacao=row["observacao"],
        )
        if resultado:
            objetivos.append(resultado["objetivo"])
            categorias.append(resultado["categoria"])
        else:
            objetivos.append("Não mapeado")
            categorias.append("Não mapeado")

    df["objetivo"]  = objetivos
    df["categoria"] = categorias

    return df


def verificar_inconsistencias(df: pd.DataFrame) -> list[str]:

    alertas = []

    qtd_negativos = len(df[df["valor_empenhado"] < 0])
    if qtd_negativos:
        alertas.append(
            f"Foram encontrados {qtd_negativos} registro(s) com valor empenhado negativo."
        )

    qtd_negativos = len(df[df["valor_liquidado"] < 0])
    if qtd_negativos:
        alertas.append(
            f"Foram encontrados {qtd_negativos} registro(s) com valor liquidado negativo."
        )

    qtd_nao_mapeados = len(df[df["objetivo"] == "Não mapeado"])
    if qtd_nao_mapeados:
        alertas.append(
            f"Existem {qtd_nao_mapeados} registro(s) sem classificação."
        )

    return alertas


def processar_relatorio(arquivo, mes: str, ano: int) -> tuple[pd.DataFrame, pd.DataFrame, list]:

# Fluxo de processamento: leitura, validação, limpeza, classificação e geração de alertas
    
    df_bruto = ler_relatorio(arquivo)

    valido, mensagem = validar_estrutura(df_bruto)
    if not valido:
        raise ValueError(mensagem)

    df_dados        = identificar_linhas_dados(df_bruto)
    df_limpo        = limpar_dados(df_dados)

    if df_limpo.empty:
        raise ValueError(
            "Nenhum dado válido foi encontrado no relatório após o processamento."
        )

    df_classificado = classificar_despesas(df_limpo)

    df_classificado["mes"] = mes
    df_classificado["ano"] = ano

    df_nao_mapeado = df_classificado[df_classificado["objetivo"] == "Não mapeado"].copy()
    alertas        = verificar_inconsistencias(df_classificado)

    

    return df_classificado, df_nao_mapeado, alertas