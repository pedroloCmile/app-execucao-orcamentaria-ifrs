import base64
import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from storage.google_sheets import carregar_dados_processados
from core.indicadores import (
    calcular_resumo_geral,
    calcular_execucao_por_acao,
    calcular_execucao_por_perspectiva,
    calcular_execucao_por_objetivo,
    calcular_execucao_por_categoria,
    calcular_todos_indicadores,
)
from core.get_plano import get_plano

px.defaults.template = "plotly_white"

def carregar_css():
    with open("assets/style.css", encoding="utf-8") as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )


st.set_page_config(
    page_title="Plano de Ação 2026 · IFRS Farroupilha",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

carregar_css()

COR_PRIMARIA   = "#2D8C4E"
COR_ESCURA     = "#1B4D2E"
COR_CLARA      = "#81C784"
COR_PAGO       = "#C8E6C9"
COR_VERMELHO   = "#E53935"
COR_AMARELO    = "#F9A825"
COR_NEUTRO     = "#E0E0E0"

PALETA = [
    "#2D8C4E", "#1565C0", "#EF6C00", "#8E24AA", "#D81B60",
    "#00897B", "#6D4C41", "#546E7A", "#C62828", "#F9A825",
]

ANO = 2026


def fmt(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def fmt_pct(valor: float) -> str:
    return f"{valor:.1f}%"

def html(content: str):
    st.markdown(content.strip(), unsafe_allow_html=True)

def layout_grafico(**overrides) -> dict:
    base = dict(
        font=dict(family="DM Sans, sans-serif", size=14, color="#374151"),
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(l=10, r=180, t=15, b=15),
        hoverlabel=dict(bgcolor="white", font_size=13, font_family="DM Sans, sans-serif"),
    )
    base.update(overrides)
    return base


ORDEM_MESES = [
    "Janeiro", "Fevereiro", "Março", "Abril",
    "Maio", "Junho", "Julho", "Agosto",
    "Setembro", "Outubro", "Novembro", "Dezembro",
]

with st.spinner("Carregando dados..."):
    df_completo = carregar_dados_processados()

if df_completo.empty:
    st.warning("Nenhum dado encontrado. Envie o relatório mensal pela tela de **Upload**.")
    st.stop()

def get_logo_base64():
    logo_path = "assets/logo_ifrs.png"
    if os.path.exists(logo_path):
        with open(logo_path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return None

logo_b64 = get_logo_base64()
logo_html = f'<img src="data:image/png;base64,{logo_b64}" style="height:80px;object-fit:contain">' if logo_b64 else ""
 
st.markdown(f"""
<div style="
    background: linear-gradient(135deg, #1B4D2E 0%, #2D8C4E 100%);
    border-radius: 14px;
    padding: 1.4rem 2rem;
    display: flex;
    align-items: center;
    gap: 1.4rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 4px 20px rgba(27,77,46,0.18);
">
    {logo_html}
    <div style="width:1px;height:48px;background:rgba(255,255,255,0.25)"></div>
    <div>
        <div style="font-size:2.1rem;font-weight:500;color:white;letter-spacing:-0.02em;line-height:1.2">
            Análise da execução orçamentária · IFRS Campus Farroupilha
        </div>
        <div style="font-size:1rem;color:rgba(255,255,255,0.8);margin-top:0.3rem;font-weight:400">
            Acompanhe a execução orçamentária do Plano de Ação 2026 do campus.
        </div>
    </div>
</div>
""", unsafe_allow_html=True)



meses_disp = df_completo[["ano", "mes"]].drop_duplicates().copy()
meses_disp["_ord"] = meses_disp["mes"].apply(lambda x: ORDEM_MESES.index(x) if x in ORDEM_MESES else 99)
meses_disp = meses_disp.sort_values(["ano", "_ord"])
opcoes_mes = [f"{r['mes']}/{r['ano']}" for _, r in meses_disp.iterrows()]

st.markdown(
        '<p class="section-label">Filtros</p>',
        unsafe_allow_html=True
    )

col_mes, col_acao, col_cat, col_obj = st.columns([2, 3, 3, 3])

with col_mes:
    selecao = st.selectbox("Mês", opcoes_mes, index=len(opcoes_mes) - 1)

mes_sel, ano_sel = selecao.split("/")
ano_sel = int(ano_sel)

df_mes = df_completo[(df_completo["mes"] == mes_sel) & (df_completo["ano"] == ano_sel)].copy()


with col_acao:
    acoes = (["Todas"] + sorted(df_mes["acao_desc"].dropna().unique().tolist())
             if "acao_desc" in df_mes.columns else ["Todas"])
    acao_sel = st.selectbox("Ação", acoes)

with col_cat:
    cats = ["Todas"] + sorted(df_mes["categoria"].dropna().unique().tolist())
    cat_sel = st.selectbox("Categoria", cats)

with col_obj:
    objs = ["Todos"] + sorted(df_mes["objetivo"].dropna().unique().tolist())
    obj_sel = st.selectbox("Objetivo", objs)

df = df_mes.copy()
if acao_sel != "Todas" and "acao_desc" in df.columns:
    df = df[df["acao_desc"] == acao_sel]
if cat_sel != "Todas":
    df = df[df["categoria"] == cat_sel]
if obj_sel != "Todos":
    df = df[df["objetivo"] == obj_sel]


tab_resumo, tab_exec, tab_evolucao, tab_dados = st.tabs([
    "📊  Visão Geral",
    "📂  Execução",
    "📅  Evolução",
    "🗂️  Dados",
])


# Aba 1 — Visão Geral

with tab_resumo:

    resumo = calcular_resumo_geral(df_mes, ANO)
    st.markdown(
        '<p class="section-label">Geral</p>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    for col, label, valor, sub in [
        (c1, "Total Orçado",    fmt(resumo['total_orcado']),    "Plano de Ação 2026"),
        (c2, "Empenhado",       fmt(resumo['total_empenhado']), f"{fmt_pct(resumo['perc_execucao'])} do orçado"),
        (c3, "Liquidado",       fmt(resumo['total_liquidado']), "&nbsp;"),
        (c4, "Pago",            fmt(resumo['total_pago']),      "&nbsp;"),
    ]:
        destaque = " destaque" if label == "% Execução Geral" else ""
        with col:
            st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">{label}</div>
                <div class="kpi-value{destaque}">{valor}</div>
                <div class="kpi-sub">{sub}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)


    maior_acao  = "-"
    maior_valor = 0
    maior_pct   = 0

    if "acao_desc" in df.columns:
        df_acoes = calcular_execucao_por_acao(df)
        if not df_acoes.empty:
            maior       = df_acoes.iloc[0]
            maior_acao  = maior["acao_desc"]
            maior_valor = maior["total_empenhado"]
            maior_pct   = (
                maior_valor / df_acoes["total_empenhado"].sum() * 100
            )

    perc_exec = resumo["perc_execucao"]

    if perc_exec >= 85:
        status_situacao = "on-track"
        status_text     = "✓ Dentro do esperado"
    elif perc_exec >= 60:
        status_situacao = "warning"
        status_text     = "⚠ Atenção"
    else:
        status_situacao = "danger"
        status_text     = "↑ Aceleração necessária"

    meses_passados  = ORDEM_MESES.index(mes_sel) + 1
    proj_12_meses   = perc_exec / meses_passados * 12

    perc_exec_str       = f"{perc_exec:.1f}"
    proj_12_str         = f"{proj_12_meses:.1f}"
    maior_valor_fmt     = fmt(maior_valor)
    maior_pct_str       = f"{maior_pct:.1f}"
    total_emp_fmt       = fmt(resumo['total_empenhado'])
    mes_ano             = f"{mes_sel}/{ano_sel}"

    st.markdown('<p class="section-label">Situação Atual</p>', unsafe_allow_html=True)

    html_situacao = f"""
    <div class="situacao-container">

        <div class="situacao-card-primary">
            <div>
                <div class="situacao-label-primary">Execução Acumulada</div>
                <div class="situacao-valor-primary" style="color:white">
                    {perc_exec_str}
                </div>
                <div class="situacao-sub-primary">
                    do orçamento anual está empenhado até
                    <strong>{mes_ano}</strong>
                </div>
            </div>

        </div>

        <div class="situacao-card-secondary">
            <div class="situacao-secondary-label">Maior Ação Executada</div>
            <div class="situacao-secondary-value">{maior_acao}</div>
            <div class="situacao-secondary-detail">
                <strong>{maior_valor_fmt}</strong> empenhados | {maior_pct_str}% do total<br>
            </div>
        </div>

    </div>

    """

    st.html(html_situacao)

   

    perc            = min(resumo["perc_execucao"], 100)
    falta_valor     = resumo["total_orcado"] - resumo["total_empenhado"]
    falta_pct       = 100 - resumo["perc_execucao"]
    meses_restantes = 12 - meses_passados


    perc_str        = f"{min(perc, 100):.1f}"
    fill_text       = '' if perc < 15 else f'<div class="progresso-bar-fill-text">{perc:.1f}%</div>'
    falta_valor_fmt = fmt(max(falta_valor, 0))
    falta_pct_str   = f"{max(falta_pct, 0):.1f}"

    st.markdown('<p class="section-label">Situação Atual</p>', unsafe_allow_html=True)


    html_progresso = f"""
    <div class="progresso-container">
        <div class="progresso-header">
            <div class="progresso-title-group">
                <p>Percentual do orçamento de 2026 já executado</p>
            </div>
            <div class="progresso-timeline">
                <span><strong>{meses_passados}</strong> meses passados</span>
                <span style="color:#D1D5DB">•</span>
                <span><strong>{meses_restantes}</strong> restantes</span>
            </div>
        </div>

        <div class="progresso-bar-container">
            <div class="progresso-bar-label">
            </div>
            <div class="progresso-bar-bg">
                <div class="progresso-bar-fill" style="width:{perc_str}%">
                    {fill_text}
                </div>
            </div>
        </div>

        <div class="progresso-details">
            <div class="progresso-detail-card positive">
                <div class="progresso-detail-label">💰 Empenhado</div>
                <div class="progresso-detail-value positive">{total_emp_fmt}</div>
                <div class="progresso-detail-sub">
                    <strong>{perc_str}%</strong> do orçamento total anual
                </div>
            </div>

            <div class="progresso-detail-card warning">
                <div class="progresso-detail-label">📊 Saldo Disponível</div>
                <div class="progresso-detail-value ">{falta_valor_fmt}</div>
                <div class="progresso-detail-sub">
                    <strong>{falta_pct_str}%</strong> ainda não executado
                </div>
            </div>
        </div>
    </div>
    """

    st.html(html_progresso)
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)



    st.markdown('<p class="section-label">Indicadores do Plano</p>', unsafe_allow_html=True)

    meses_ate_sel = [m for m in ORDEM_MESES if ORDEM_MESES.index(m) <= ORDEM_MESES.index(mes_sel)]
    df_acumulado  = df_completo[
        (df_completo["ano"] == ano_sel) & (df_completo["mes"].isin(meses_ate_sel))
    ].copy()
    n_meses     = len(df_acumulado["mes"].unique())
    indicadores = calcular_todos_indicadores(df_mes, df_acumulado, ANO)
    cols_ind    = st.columns(len(indicadores))

    for col, ind in zip(cols_ind, indicadores):
        status   = "ok" if ind["atingido"] else "nok"
        icone    = "✓"  if ind["atingido"] else "↑"
        pct_barra = min(ind["realizado"] / ind["meta"] * 100, 100) if ind["meta"] > 0 else 0

        cor_barra       = '#2D8C4E' if ind["atingido"] else '#E53935'
        realizado_str   = f"{ind['realizado']:.2f}"
        meta_str        = f"{ind['meta']:.2f}"
        falta_str       = f"{ind['falta']:.2f}"
        status_texto    = 'Atingido' if ind['atingido'] else f"Falta {falta_str}%"
        meses_label     = 'mês' if n_meses == 1 else 'meses'
        pct_barra_str   = f"{pct_barra:.1f}"

        with col:
            st.markdown(f"""
            <div class="ind-card {status}">
                <div class="ind-cod">{ind['indicador']}</div>
                <div class="ind-desc">{ind['descricao']}</div>
                <div class="ind-valor {status}">{realizado_str}%</div>
                <div class="ind-meta">Meta anual: {meta_str}%</div>
                <div style="margin:0.5rem 0 0.2rem 0">
                    <div style="background:#F3F4F6;border-radius:4px;height:5px;overflow:hidden">
                        <div style="width:{pct_barra_str}%;height:100%;border-radius:4px;background:{cor_barra}"></div>
                    </div>
                </div>
                <div class="ind-meta" style="display:flex;justify-content:space-between">
                    <span>{icone} {status_texto}</span>
                    <span style="color:#9CA3AF">{n_meses} {meses_label} acum.</span>
                </div>
            </div>""", unsafe_allow_html=True)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)



    st.markdown('<p class="section-label">Distribuição por Categoria</p>', unsafe_allow_html=True)

    df_cat = calcular_execucao_por_categoria(df)

    if df_cat.empty:
        st.info("Nenhuma categoria identificada nos dados filtrados.")
    else:
        col_pizza, col_detalhe = st.columns([3, 2])

        with col_pizza:
            fig_pizza = go.Figure(go.Pie(
                labels=df_cat["categoria"],
                values=df_cat["total_empenhado"],
                hole=0.55, sort=False,
                marker=dict(colors=PALETA[:len(df_cat)], line=dict(color="white", width=2)),
                textinfo="none",
                pull=[0.02 if v < 5 else 0 for v in (df_cat["total_empenhado"] / df_cat["total_empenhado"].sum() * 100)],
                textfont=dict(size=14, family="DM Mono"),
                hovertemplate="<b>%{label}</b><br>%{value:,.2f}<br>%{percent}<extra></extra>",
            ))
            fig_pizza.update_layout(
                **layout_grafico(margin=dict(l=10, r=180, t=15, b=15)),
                height=450, showlegend=False,
                annotations=[dict(
                    text=f"<b>{fmt_pct(resumo['perc_execucao'])}</b><br><span style='font-size:12px'>execução</span>",
                    x=0.5, y=0.5, font=dict(size=18, family="DM Sans"), showarrow=False,
                )],
            )
            st.plotly_chart(fig_pizza, use_container_width=True, config={"displayModeBar": False})

        with col_detalhe:
            total_emp_cat = df_cat["total_empenhado"].sum()
            st.markdown("<br>", unsafe_allow_html=True)
            for i, (_, row) in enumerate(df_cat.iterrows()):
                pct     = row["total_empenhado"] / total_emp_cat * 100 if total_emp_cat > 0 else 0
                pct_s   = f"{min(pct, 100):.1f}"
                cor     = PALETA[i % len(PALETA)]
                val_fmt = fmt(row["total_empenhado"])
                st.markdown(f"""
                <div class="prog-wrap">
                    <div class="prog-label">{row['categoria']}</div>
                    <div class="prog-bar-bg">
                        <div class="prog-bar-fill" style="width:{pct_s}%;background:{cor};"></div>
                    </div>
                    <div class="prog-caption"><b>{val_fmt}</b> | <b>{pct_s}%</b></div>
                </div>""", unsafe_allow_html=True)
         
# Aba 2 — Execução 

with tab_exec:

    st.markdown('<p class="section-label">Por Perspectiva Estratégica</p>', unsafe_allow_html=True)
    df_persp = calcular_execucao_por_perspectiva(df, ANO)

    if df_persp.empty:
        st.info("Nenhuma perspectiva identificada.")
    else:
        df_persp = df_persp.sort_values("total_empenhado", ascending=True)
        fig_persp = go.Figure(go.Bar(
            x=df_persp["total_empenhado"],
            y=df_persp["perspectiva"],
            orientation="h",
            marker_color=COR_PRIMARIA,
            text=[fmt(v) for v in df_persp["total_empenhado"]],
            textposition="outside",
            textfont=dict(size=14, family="DM Mono", color="#374151"),
            hovertemplate="<b>%{y}</b><br>%{x:,.2f}<extra></extra>",
        ))
        fig_persp.update_layout(
            **layout_grafico(margin=dict(l=10, r=20, t=15, b=15)),
            height=max(200, len(df_persp) * 52),
            xaxis=dict(showticklabels=False, showgrid=False, zeroline=False,
                       range=[0, df_persp["total_empenhado"].max() * 1.25]),
            yaxis=dict(tickfont=dict(size=13)),
        )
        st.plotly_chart(fig_persp, use_container_width=True, config={"displayModeBar": False})

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<p class="section-label">Por Objetivo Estratégico</p>', unsafe_allow_html=True)

    df_obj = calcular_execucao_por_objetivo(df, ANO)
    df_obj_f = df_obj[df_obj["valor_orcado"] > 0].copy()

    if df_obj_f.empty:
        st.info("Nenhum objetivo com valor orçado nos dados filtrados.")
    else:
        fig_obj = go.Figure()
        for serie, cor, nome in [
            ("valor_orcado",    COR_NEUTRO,   "Orçado"),
            ("total_empenhado", COR_PRIMARIA, "Empenhado"),
            ("total_liquidado", COR_CLARA,    "Liquidado"),
            ("total_pago",      COR_PAGO,     "Pago"),
        ]:
            fig_obj.add_trace(go.Bar(
                name=nome,
                x=df_obj_f["objetivo"],
                y=df_obj_f[serie],
                marker_color=cor,
                marker_line_width=0,
                hovertemplate=f"<b>%{{x}}</b> · {nome}<br>R$ %{{y:,.2f}}<extra></extra>",
            ))
        fig_obj.update_layout(
            **layout_grafico(),
            barmode="group", height=380,
            legend=dict(
                orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
                font=dict(size=13),
            ),
            xaxis=dict(tickfont=dict(size=13)),
            yaxis=dict(
                showgrid=True, gridcolor="#F3F4F6",
                tickprefix="R$ ", tickformat=",.0f",
                tickfont=dict(size=12, family="DM Mono"),
            ),
        )
        st.plotly_chart(fig_obj, use_container_width=True, config={"displayModeBar": False})

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)



    st.markdown(
        '<p class="section-label">Top 5 Objetivos Executados</p>',
        unsafe_allow_html=True
    )

    ranking = df_obj_f.copy()

    ranking["% Execução"] = (
        ranking["total_empenhado"]
        / ranking["valor_orcado"]
        * 100
    ).round(1)

    ranking = ranking.sort_values(
        "% Execução",
        ascending=False
    )

    st.dataframe(
        ranking[
            [
                "objetivo",
                "valor_orcado",
                "total_empenhado",
                "% Execução"
            ]
        ].head(5),
        use_container_width=True,
        hide_index=True
    )

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    st.markdown('<p class="section-label">Por Ação (Top 10)</p>', unsafe_allow_html=True)

    if "acao_desc" not in df.columns:
        st.info("Dados sem informação de ação.")
    else:
        df_acao = calcular_execucao_por_acao(df)
        if df_acao.empty:
            st.info("Nenhuma ação identificada.")
        else:
            total_acoes = df_acao["total_empenhado"].sum()
            df_acao["pct"] = df_acao["total_empenhado"] / total_acoes * 100
            top10 = df_acao.nlargest(10, "total_empenhado").sort_values("pct", ascending=True)

            fig_acao = go.Figure(go.Bar(
                x=top10["pct"],
                y=top10["acao_desc"],
                orientation="h",
                marker=dict(
                    color=top10["pct"],
                    colorscale=[[0, COR_CLARA], [1, COR_ESCURA]],
                    showscale=False,
                ),
                text=[f"{v:.1f}%" for v in top10["pct"]],
                textposition="outside",
                textfont=dict(size=14, family="DM Mono", color="#374151"),
                customdata=top10["total_empenhado"],
                hovertemplate="<b>%{y}</b><br>%{customdata:,.2f} (%{x:.1f}%)<extra></extra>",
            ))
            fig_acao.update_layout(
                **layout_grafico(margin=dict(l=10, r=20, t=15, b=15)),
                height=max(300, len(top10) * 42),
                xaxis=dict(showticklabels=False, showgrid=False, zeroline=False,
                           range=[0, top10["pct"].max() * 1.18]),
                yaxis=dict(tickfont=dict(size=13)),
            )
            st.plotly_chart(fig_acao, use_container_width=True, config={"displayModeBar": False})


# Aba 3 — Evolução 

with tab_evolucao:

    df_hist = df_completo.copy()
    if acao_sel != "Todas" and "acao_desc" in df_hist.columns:
        df_hist = df_hist[df_hist["acao_desc"] == acao_sel]
    if cat_sel != "Todas":
        df_hist = df_hist[df_hist["categoria"] == cat_sel]
    if obj_sel != "Todos":
        df_hist = df_hist[df_hist["objetivo"] == obj_sel]

    if df_hist.empty or "mes" not in df_hist.columns:
        st.info("Nenhum histórico disponível ainda.")
    else:
        df_evo = df_hist.groupby(["ano", "mes"]).agg(
            total_empenhado=("valor_empenhado", "sum"),
        ).reset_index()
        df_evo["_ord"] = df_evo["mes"].apply(lambda x: ORDEM_MESES.index(x) if x in ORDEM_MESES else 99)
        df_evo = df_evo.sort_values(["ano", "_ord"])
        df_evo["mes_ano"] = df_evo["mes"] + "/" + df_evo["ano"].astype(str)

        plano = get_plano(ANO)
        total_orcado_ano = sum(
            obj["valor_orcado"]
            for persp in plano["perspectivas"].values()
            for obj in persp["objetivos"].values()
        )

        df_evo["empenhado_acum"] = df_evo["total_empenhado"].cumsum()
        df_evo["perc_acum"]     = (df_evo["empenhado_acum"] / total_orcado_ano * 100).round(1)
        df_evo["perc_mensal"]   = (df_evo["total_empenhado"] / total_orcado_ano * 100).round(1)

        n_meses_reais = ORDEM_MESES.index(mes_sel) + 1
        meta_prop = round(100 / 12 * n_meses_reais, 1)

        st.markdown('<p class="section-label">% Acumulado do orçamento anual</p>', unsafe_allow_html=True)

        fig_linha = go.Figure()
        fig_linha.add_trace(go.Scatter(
            x=df_evo["mes_ano"],
            y=df_evo["perc_acum"],
            mode="lines+markers",
            name="Acumulado",
            line=dict(color=COR_PRIMARIA, width=2.5),
            marker=dict(size=9, color=COR_PRIMARIA, symbol="circle"),
            fill="tozeroy",
            fillcolor="rgba(45,140,78,0.08)",
            hovertemplate="%{x}<br><b>%{y:.1f}%</b><extra></extra>",
        ))

        ultimo_idx = df_evo.index[-1]
        for i, row in df_evo.iterrows():
            eh_ultimo = (i == ultimo_idx)
            fig_linha.add_annotation(
                x=row["mes_ano"],
                y=row["perc_acum"],
                text=f"{row['perc_acum']}%",
                showarrow=False,
                yshift=14,
                xshift=-18 if eh_ultimo else 0,
                font=dict(size=14, family="DM Mono", color="#374151"),
            )

        fig_linha.add_hline(
            y=meta_prop,
            line_dash="dot",
            line_color=COR_AMARELO,
            line_width=1.5,
            annotation_text=f"Meta proporcional: {meta_prop}%",
            annotation_position="bottom right",
            annotation_font=dict(size=12, color=COR_AMARELO),
        )
        fig_linha.update_layout(
            **layout_grafico(margin=dict(l=10, r=20, t=35, b=15)),
            height=320,
            showlegend=False,
            xaxis=dict(tickfont=dict(size=12), tickangle=-30),
            yaxis=dict(
                ticksuffix="%", showgrid=True, gridcolor="#F3F4F6",
                range=[0, max(df_evo["perc_acum"].max() * 1.2, meta_prop * 1.2)],
                tickfont=dict(size=12, family="DM Mono"),
            ),
        )
        st.plotly_chart(fig_linha, use_container_width=True, config={"displayModeBar": False})

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        st.markdown('<p class="section-label">% empenhado por mês</p>', unsafe_allow_html=True)

        fig_barra = go.Figure(go.Bar(
            x=df_evo["mes_ano"],
            y=df_evo["perc_mensal"],
            marker_color=COR_PRIMARIA,
            marker_line_width=0,
            text=[f"{v}%" for v in df_evo["perc_mensal"]],
            textposition="outside",
            textfont=dict(size=14, family="DM Mono", color="#374151"),
            hovertemplate="%{x}<br><b>%{y:.1f}%</b><extra></extra>",
        ))
        fig_barra.update_layout(
            **layout_grafico(margin=dict(l=10, r=20, t=35, b=15)),
            height=320,
            xaxis=dict(tickfont=dict(size=12), tickangle=-30),
            yaxis=dict(
                ticksuffix="%", showgrid=True, gridcolor="#F3F4F6",
                tickfont=dict(size=12, family="DM Mono"),
                range=[0, df_evo["perc_mensal"].max() * 1.2],
            ),
        )
        st.plotly_chart(fig_barra, use_container_width=True, config={"displayModeBar": False})

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        st.markdown('<p class="section-label">Resumo mensal</p>', unsafe_allow_html=True)

        df_tab = df_evo[["mes_ano", "total_empenhado", "perc_mensal", "perc_acum"]].copy()
        df_tab.columns = ["Mês/Ano", "Total Empenhado", "% Mensal", "% Acumulado"]
        df_tab["Total Empenhado"] = df_tab["Total Empenhado"].apply(fmt)
        df_tab["% Mensal"]        = df_tab["% Mensal"].apply(lambda x: f"{x:.1f}%")
        df_tab["% Acumulado"]     = df_tab["% Acumulado"].apply(lambda x: f"{x:.1f}%")
        st.dataframe(df_tab, use_container_width=True, hide_index=True)

# Aba 4 — Dados completos

with tab_dados:

    st.markdown('<p class="section-label">Registros Classificados</p>', unsafe_allow_html=True)

    total_lin    = len(df)
    nao_mapeadas = len(df[df["objetivo"] == "Não mapeado"]) if "objetivo" in df.columns else 0
    pct_mapeadas = (1 - nao_mapeadas / total_lin) * 100 if total_lin > 0 else 0

    m1, m2, m3 = st.columns(3)
    m1.metric("Total de linhas", f"{total_lin:,}".replace(",", "."))
    m2.metric("Não mapeadas", f"{nao_mapeadas:,}".replace(",", "."))
    m3.metric("% Mapeado", f"{pct_mapeadas:.1f}%")

    st.markdown("<br>", unsafe_allow_html=True)
    st.dataframe(df, use_container_width=True, hide_index=True)

st.markdown('<div class="divider"></div>', unsafe_allow_html=True)