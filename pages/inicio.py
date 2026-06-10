
import streamlit as st

st.set_page_config(
    page_title="Plano de Ação 2026",
    page_icon="🎓",
    layout="wide"
)


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.hero-card {
    background: linear-gradient(135deg, #1B4D2E 0%, #2D8C4E 100%);
    padding: 48px;
    border-radius: 16px;
    margin-bottom: 40px;
    color: white;
}
.hero-title {
    font-size: 2rem;
    font-weight: 700;
    margin: 0 0 12px 0;
    letter-spacing: -0.02em;
}
.hero-subtitle {
    font-size: 1rem;
    font-weight: 400;
    color: #C8E6C9;
    margin: 0;
}
.hero-desc {
    font-size: 1rem;
    margin-top: 20px;
    line-height: 1.7;
    max-width: 900px;
    color: #E8F5E9;
}

.fluxo-container {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
    margin: 40px 0;
    flex-wrap: wrap;
}
.fluxo-step {
    flex: 1;
    min-width: 200px;
    background: white;
    border: 2px solid #E5E7EB;
    border-radius: 12px;
    padding: 24px;
    text-align: center;
    transition: all 0.3s;
}
.fluxo-step:hover {
    border-color: #2D8C4E;
    box-shadow: 0 8px 24px rgba(45, 140, 78, 0.15);
}
.fluxo-icon {
    font-size: 2.4rem;
    margin-bottom: 12px;
}
.fluxo-title {
    font-size: 1.05rem;
    font-weight: 600;
    color: #111827;
    margin: 0 0 8px 0;
}
.fluxo-desc {
    font-size: 0.85rem;
    color: #6B7280;
    line-height: 1.5;
    margin: 0;
}



.card-feature {
    background: white;
    border: 1px solid #E5E7EB;
    border-radius: 12px;
    padding: 24px;
    text-align: center;
    transition: all 0.3s;
}
.card-feature:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 20px rgba(45, 140, 78, 0.10);
}
.card-icon {
    font-size: 2.2rem;
    margin-bottom: 12px;
}
.card-title {
    font-size: 1.1rem;
    font-weight: 600;
    color: #1B4D2E;
    margin: 0 0 8px 0;
}
.card-desc {
    font-size: 0.85rem;
    color: #6B7280;
    line-height: 1.6;
    margin: 0;
}

.audience-box {
    background: #F8FAF8;
    border-left: 4px solid #2D8C4E;
    padding: 20px 24px;
    border-radius: 8px;
    margin-bottom: 16px;
}
.audience-role {
    font-size: 0.95rem;
    font-weight: 600;
    color: #1B4D2E;
    margin: 0 0 6px 0;
}
.audience-desc {
    font-size: 0.85rem;
    color: #6B7280;
    margin: 0;
}

.cta-button {
    display: inline-block;
    background: #2D8C4E;
    color: white;
    padding: 12px 32px;
    border-radius: 8px;
    text-decoration: none;
    font-weight: 600;
    font-size: 0.95rem;
    margin-top: 20px;
    transition: all 0.3s;
}
.cta-button:hover {
    background: #1B4D2E;
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(27, 77, 46, 0.25);
}
</style>
""", unsafe_allow_html=True)


st.markdown("""
<div class="hero-card">
    <h1 class="hero-title">Acompanhamento do Plano de Ação</h1>
    <h3 class="hero-subtitle">🏫 IFRS Campus Farroupilha · 2026  </h3>
    <br>
</div>
""", unsafe_allow_html=True)


st.markdown("### 🎯 Objetivo do Sistema")

st.info("""
Esta plataforma foi desenvolvida para apoiar o setor de administração e planejamento no acompanhamento da execução
orçamentária do Plano de Ação do IFRS Campus Farroupilha.

A partir dos relatórios mensais de empenho extraídos do Tesouro Gerencial,
o sistema relaciona as despesas aos objetivos institucionais previstos no
Plano de Ação, organizando as informações em dashboards interativos que
facilitam a análise da aplicação dos recursos e o acompanhamento da execução
orçamentária.
""")


st.markdown("### Fluxo do sistema")

st.markdown("""
<div class="fluxo-container">
    <div class="fluxo-step">
        <div class="fluxo-icon">📤</div>
        <h3 class="fluxo-title">1. Envio</h3>
        <p class="fluxo-desc">Upload do arquivo do empenho mensal do Tesouro Gerencial - SIAFI no sistema</p>
    </div>
    <div style="text-align: center; color: #2D8C4E; font-weight: 700; font-size: 1.5rem;">→</div>
    <div class="fluxo-step">
        <div class="fluxo-icon">⚙️</div>
        <h3 class="fluxo-title">2. Processamento</h3>
        <p class="fluxo-desc">Validação automática e classificação das despesas por objetivo</p>
    </div>
    <div style="text-align: center; color: #2D8C4E; font-weight: 700; font-size: 1.5rem;">→</div>
    <div class="fluxo-step">
        <div class="fluxo-icon">📊</div>
        <h3 class="fluxo-title">3. Visualização</h3>
        <p class="fluxo-desc">Exibição dos indicadores e execução do orçamento no dashboard</p>
    </div>
</div>
""", unsafe_allow_html=True)


st.markdown("### Módulos do sistema")

c1, c2, c3 = st.columns(3, gap="large")

with c1:

    st.info("📤 Upload")

    st.markdown("""
**Finalidade**

Receber os relatórios mensais exportados do Tesouro Gerencial e incorporá-los à base histórica do sistema.

**Nesta página você pode:**

- Enviar arquivos XLS ou XLSX;
- Detectar automaticamente o mês de referência;
- Validar a estrutura do arquivo;
- Identificar despesas não mapeadas;
- Consultar o histórico de uploads realizados.
""")

with c2:

    st.success("📊 Dashboard")

    st.markdown("""
**Finalidade**

Disponibilizar uma visão consolidada da execução orçamentária do Plano de Ação.

**Nesta página você pode:**

- Acompanhar indicadores institucionais;
- Analisar valores empenhados, liquidados e pagos;
- Visualizar execução por objetivo estratégico;
- Consultar categorias de despesa;
- Avaliar a evolução histórica do orçamento.
""")

with c3:

    st.warning("⚙️ Plano de Ação")

    st.markdown("""
**Finalidade**

Apresentar a estrutura estratégica utilizada para classificação dos registros.

**Nesta página você pode:**

- Visualizar os objetivos institucionais;
- Conferir indicadores e metas;
- Ver valores orçados;
- Entender a lógica adotada para a classificação das despesas.
""")
    

st.markdown("---")

 
st.markdown("### 📁 Como enviar o relatório")



with st.expander("👣 Passo a passo do upload", expanded=True):
    st.markdown("""
    1. **Exporte o relatório do SIAFI**
       - Acesse o portal do SIAFI e gere o relatório de empenho mensal do Tesouro Gerencial
       - Aplique os filtros para retornar as colunas com as informações necessárias (as colunas estão listadas na seção expansível abaixo: "Estrutura esperada do arquivo")
       - Exporte em formato `.xlsx` ou `.xls`
 
    2. **Acesse a página Upload**
       - Clique em "Upload" no menu lateral
 
    3. **Selecione o arquivo**
       - Clique em "Selecione o arquivo"
       - Escolha o arquivo exportado do SIAFI (.xlsx ou .xls)
 
    4. **Confirme o processamento**
       - O sistema detectará automaticamente o mês de referência
       - Confirme o mês e ano se necessário
       - Clique em "Processar e salvar"
 
    5. **Acompanhe o resultado**
       - O sistema exibirá quantas linhas foram classificadas
       - Despesas não mapeadas serão listadas para revisão
       - Os dados estarão disponíveis no Dashboard
    """)

 
with st.expander("📄 Estrutura esperada do arquivo:", expanded=True):
        estrutura_dados = {
        "Coluna": ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"],
        "Campo": ["PI", "Descrição PI", "ND", "Descrição ND", "Subitem", "Desc. Subitem", "Observação", "Emp. Empenhado", "Emp. Liquidado", "Emp. Pago"],
        "Descrição": [
            "Código do Plano Interno",
            "Nome do Plano Interno",
            "Código da Natureza de Despesa",
            "Nome da Natureza de Despesa",
            "Código do subitem",
            "Nome do subitem",
            "Observações / Especificações",
            "Valor empenhado no mês",
            "Valor liquidado no mês",
            "Valor pago no mês"
        ],
        "Tipo": ["Texto", "Texto", "Número", "Texto", "Número", "Texto", "Texto", "Moeda", "Moeda", "Moeda"]
    }
 
        st.dataframe(
            estrutura_dados,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Coluna": st.column_config.TextColumn(width="small"),
                "Campo": st.column_config.TextColumn(width="medium"),
                "Descrição": st.column_config.TextColumn(width="large"),
                "Tipo": st.column_config.TextColumn(width="small"),
            }
        )


st.warning("""
**⚠️ Importante:**
- O arquivo deve conter **exatamente essas colunas** na **mesma ordem**
- As primeiras **3 linhas** contêm cabeçalhos e informações do relatório — são descartadas automaticamente
- **A partir da linha 4** começam os dados de despesas
- Valores devem estar em **formato numérico** (não em texto)
- O campo de observação é essencial para aplicar regras condicionais (ex: classificação de manutenção)
""")
 
st.markdown("---")



st.markdown("### Começar agora")

col_start, _ = st.columns([1.5, 2.5])
with col_start:
    st.markdown("""
    <p style="color: #6B7280; margin: 0 0 12px 0; font-size: 0.95rem;">
        Acesse a página <b>Upload</b> para enviar o primeiro relatório
    </p>
    """, unsafe_allow_html=True)

    if st.button("📤 Ir para Upload", use_container_width=True, type="primary"):
        st.switch_page("pages/upload.py")

st.markdown("---")


st.caption(
    "IFRS Campus Farroupilha · 2026"
    "Trabalho de Conclusão de Curso — Tecnologia em Análise e Desenvolvimento de Sistemas · "
    "Camile Ferreira Pedrolo"

)