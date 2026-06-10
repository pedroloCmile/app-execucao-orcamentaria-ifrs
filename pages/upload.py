
import streamlit as st
import pandas as pd
from datetime import datetime
from uuid import uuid4
from core.processamento import processar_relatorio, ler_relatorio, detectar_mes_relatorio
from storage.google_sheets import (
    salvar_dados_processados,
    salvar_log_upload,
    salvar_erros,
    carregar_log_uploads,
    excluir_dados_upload, 
    excluir_log_upload
)

st.title("📤 Upload de Relatórios")

st.markdown("""
Envie o relatório mensal exportado do Tesouro Gerencial para atualizar a base
de dados utilizada nos dashboards de acompanhamento da execução orçamentária.
""")


lista_meses = [
    "Janeiro", "Fevereiro", "Março", "Abril",
    "Maio", "Junho", "Julho", "Agosto",
    "Setembro", "Outubro", "Novembro", "Dezembro"
]

with st.container(border=True):

    st.markdown("#### 📁 Seleção do Arquivo")

    st.caption(
        "Formatos aceitos: XLSX e XLS exportados do Tesouro Gerencial"
    )

    arquivo = st.file_uploader(
        "Selecione o relatório",
        type=["xlsx", "xls"],
        label_visibility="collapsed"
    )

if arquivo:
    st.success("Arquivo carregado com sucesso.")

    col1, col2 = st.columns(2)

    col1.metric(
        "Arquivo",
        arquivo.name
    )

    col2.metric(
        "Tamanho",
        f"{round(arquivo.size / 1024, 1)} KB"
)
    df_bruto     = ler_relatorio(arquivo)
    mes_detectado = detectar_mes_relatorio(df_bruto)

    with st.container(border=True):

        st.markdown("#### 📅 Informações do Relatório")

        col1, col2 = st.columns(2)

    with col1:
        idx_mes = lista_meses.index(mes_detectado) if mes_detectado else 0
        mes     = st.selectbox("Mês de referência", lista_meses, index=idx_mes)

        if mes_detectado:
            if mes_detectado == mes:
                st.success(f"✅ Mês detectado automaticamente: **{mes_detectado}**")
            else:
                st.warning(f"⚠️ O arquivo parece ser de **{mes_detectado}** mas você selecionou **{mes}**. Confirme antes de processar.")

    with col2:
        ano_atual       = datetime.now().year
        anos_disponiveis = list(range(2026, ano_atual + 2))
        ano             = st.selectbox(
            "Ano de referência",
            anos_disponiveis,
            index=anos_disponiveis.index(ano_atual) if ano_atual in anos_disponiveis else 0
        )

    st.info(
    "ℹ️ Caso já exista um relatório para este mês/ano, "
    "o upload atual substituirá automaticamente o anterior."
    )

    if st.button("Processar e salvar", type="primary"):

        try:
         
            with st.spinner("Processando o relatório..."):

                    df_completo, df_nao_mapeado, alertas = processar_relatorio(
                        arquivo,
                        mes,
                        ano
                    )

                    upload_id = str(uuid4())

                    data_upload = datetime.now().strftime("%d/%m/%Y %H:%M")

                    df_completo["upload_id"] = upload_id

                    salvar_dados_processados(
                        df_completo,
                        mes,
                        ano,
                        upload_id
                    )

                    salvar_log_upload(
                        upload_id=upload_id,
                        data_upload=data_upload,
                        nome_arquivo=arquivo.name,
                        mes=mes,
                        ano=ano,
                        total_linhas=len(df_completo),
                        nao_mapeadas=len(df_nao_mapeado),
                    )

                    df_erros = df_nao_mapeado.copy()

                    df_erros["upload_id"] = upload_id
                    df_erros["mes"] = mes
                    df_erros["ano"] = ano

                    salvar_erros(df_erros, mes, ano)


            st.success(
                f"Relatório de {mes}/{ano} processado e salvo com sucesso!"
            )

            st.markdown("---")
            st.markdown("### Resumo do processamento")

            col1, col2, col3 = st.columns(3)

            col1.metric(
            "📄 Registros Processados",
            len(df_completo)
        )

            col2.metric(
                "✅ Classificados",
                len(df_completo) - len(df_nao_mapeado)
            )

            col3.metric(
                "⚠️ Não Mapeados",
                len(df_nao_mapeado)
            )


            if not df_nao_mapeado.empty:

                    st.warning(
                        f"{len(df_nao_mapeado)} despesa(s) não encontrada(s) no mapeamento do plano de ação."
                    )

                    with st.expander("Ver despesas não mapeadas"):

                        st.dataframe(
                            df_nao_mapeado,
                            use_container_width=True,
                            hide_index=True
                        )

            else:

                    st.info(
                        "Todas as despesas foram classificadas com sucesso."
                    )


            if alertas:

                    st.markdown("---")
                    st.markdown("### ⚠️ Inconsistências detectadas")

                    for alerta in alertas:
                        st.warning(alerta)

            else:

                    st.success(
                        "Nenhuma inconsistência detectada nos valores financeiros."
                    )


            st.markdown("---")
            st.markdown("### Preview dos dados processados")

            st.dataframe(
                    df_completo,
                    use_container_width=True,
                    hide_index=True
                )

        except Exception as e:

            st.error(f"Erro ao processar o relatório: {e}")

st.markdown("---")
    

st.markdown("### 📚 Histórico de Processamentos")

st.caption(
    "Relatórios já incorporados à base de dados."
)

df_log = carregar_log_uploads()

if df_log.empty:
        st.info("Nenhum relatório enviado ainda.")

else:

        for _, row in df_log.iterrows():

            with st.container(border=True):

                col1, col2 = st.columns([5,1])

                with col1:

                    st.markdown(
                        f"""
                        **📅 {row['mes']}/{row['ano']}**

                        Arquivo: `{row['nome_arquivo']}`

                        Upload realizado em: {row['data_upload']}
                        """
                    )

                    c1, c2 = st.columns(2)

                    c1.metric(
                        "Registros",
                        row["total_linhas"]
                    )

                    c2.metric(
                        "Não mapeadas",
                        row["nao_mapeadas"]
                    )

                with col2:

                    st.write("")

                    if st.button(
                        "🗑️ Excluir",
                        key=f"del_{row['upload_id']}",
                        use_container_width=True
                    ):

                        with st.spinner(
                            f"Excluindo {row['mes']}/{row['ano']}..."
                        ):

                            try:

                                excluir_dados_upload(
                                    row["upload_id"]
                                )

                                excluir_log_upload(
                                    row["upload_id"]
                                )

                                st.success(
                                    "Upload excluído."
                                )

                                st.rerun()

                            except Exception as e:

                                st.error(
                                    f"Erro ao excluir: {e}"
                                )