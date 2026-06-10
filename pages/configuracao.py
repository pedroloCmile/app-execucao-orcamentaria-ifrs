
import streamlit as st
import pandas as pd
from core.get_plano import get_perspectivas


st.title("🎯 Plano de Ação Institucional")
st.subheader("IFRS Campus Farroupilha · 2026")


st.markdown("""
Consulte os objetivos estratégicos, indicadores, metas e valores previstos
no Plano de Ação institucional.

As informações apresentadas nesta página servem como referência para a
classificação automática das despesas e para a análise da execução
orçamentária realizada nos dashboards.
""")

ANO = 2026
perspectivas = get_perspectivas(ANO)



def fmt_valor(x):
    return f"R$ {x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") if x > 0 else "—"

def fmt_meta(x):
    if isinstance(x, float) and x < 10:
        return f"{x * 100:.1f}%"
    return str(x)

st.markdown("---")


valor_total = sum(
    obj["valor_orcado"]
    for p in perspectivas.values()
    for obj in p["objetivos"].values()
)


total_objetivos = sum(
    len(p["objetivos"])
    for p in perspectivas.values()
)

total_indicadores = sum(
    len(obj["indicadores"])
    for p in perspectivas.values()
    for obj in p["objetivos"].values()
)


c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "💰 Orçamento Planejado",
    fmt_valor(valor_total)
)

c2.metric(
    "🎯 Objetivos Estratégicos",
    total_objetivos
)

c3.metric(
    "📊 Indicadores",
    total_indicadores
)

c4.metric(
    "🏛️ Perspectivas",
    len(perspectivas)
)

st.markdown("---")


for nome_perspectiva, dados_perspectiva in perspectivas.items():

    st.markdown(f"## {nome_perspectiva}")

    objetivos = dados_perspectiva["objetivos"]

    for cod_obj, dados_obj in objetivos.items():

        with st.expander(
            f"{cod_obj} • {dados_obj['descricao']}",
            expanded=False
        ):

            col1, col2 = st.columns([3,1])

            with col1:
                st.markdown("**Descrição do objetivo**")
                st.write(dados_obj["descricao"])

            with col2:
                st.metric(
                    "Valor Planejado",
                    fmt_valor(dados_obj["valor_orcado"])
                )

            indicadores = dados_obj["indicadores"]

            if indicadores:

                linhas = []

                for cod_ind, dados_ind in indicadores.items():

                    linhas.append({
                        "Indicador": cod_ind,
                        "Meta": dados_ind["descricao"],
                        "Valor da Meta": fmt_meta(
                            dados_ind["meta"]
                        )
                    })

                st.dataframe(
                    pd.DataFrame(linhas),
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info(
                    "Este objetivo não possui indicadores cadastrados."
                )

    st.markdown("---")