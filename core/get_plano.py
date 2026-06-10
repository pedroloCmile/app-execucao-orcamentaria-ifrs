# =============================================================================
# Funções de acesso ao Plano de Ação.

# Este arquivo centraliza a consulta de objetivos, indicadores,metas e valores orçados 
# utilizados pelos dashboards, visando facilitar futuras manutenções e atualizações do Plano de Ação.
# =============================================================================

from config.plano_acao import PLANO_2026


def get_plano(ano: int) -> dict:
    planos = {
        2026: PLANO_2026,
    }

    if ano not in planos:
        raise ValueError(f"Plano de ação para o ano {ano} não encontrado. Anos disponíveis: {list(planos.keys())}")

    return planos[ano]


def get_perspectivas(ano: int) -> dict:
    return get_plano(ano)["perspectivas"]


def get_objetivo(ano: int, cod_objetivo: str) -> dict:
    perspectivas = get_perspectivas(ano)

    for perspectiva in perspectivas.values():
        objetivos = perspectiva["objetivos"]
        if cod_objetivo in objetivos:
            return objetivos[cod_objetivo]

    raise ValueError(f"Objetivo '{cod_objetivo}' não encontrado no plano {ano}.")


def get_meta_indicador(ano: int, cod_objetivo: str, cod_indicador: str) -> float:
    objetivo = get_objetivo(ano, cod_objetivo)

    indicadores = objetivo["indicadores"]
    if cod_indicador not in indicadores:
        raise ValueError(f"Objetivo '{cod_objetivo}' não possui indicadores definidos.")

    return indicadores[cod_indicador]["meta"]


def get_valor_orcado(ano: int, cod_objetivo: str) -> float:
    return get_objetivo(ano, cod_objetivo)["valor_orcado"]