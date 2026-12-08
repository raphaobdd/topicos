"""Interface Streamlit — rode com:  streamlit run app.py"""
from __future__ import annotations

import streamlit as st
import json
from pathlib import Path
import pandas as pd

from dengue import config
from dengue.orchestrator import criar_orquestrador
from dengue.perguntas import PERGUNTAS, ROTULOS
from dengue.review import aplicar_revisao
from dengue.safety import verificar_seguranca
from dengue.schemas import DESCRICAO_GRUPOS, GRUPOS_DADOS, Resposta

st.set_page_config(page_title="Triagem de dengue (protótipo)", page_icon="🩺", layout="centered")


pagina = st.sidebar.radio("Área", ["Triagem", "Avaliação técnica"])
if pagina == "Avaliação técnica":
    st.title("Avaliação técnica")
    st.caption("Resultados experimentais; não representam validação clínica nem risco individual.")
    st.info("O alvo SINAN (CLASSI_FIN 11/12 versus 10) não equivale aos grupos de manejo A/B/C/D.")
    comparacao = Path("models/comparacao.json")
    benchmark = Path("models/benchmark.json")
    modelo_ativo = Path("models/xgboost_dengue.metricas.json")
    if modelo_ativo.exists():
        ativo = json.loads(modelo_ativo.read_text(encoding="utf-8"))
        st.subheader("Modelo ativo: XGBoost")
        st.caption(f"Amostra: {ativo['origem'].get('amostra_aleatoria')} registros · Treino: {ativo['n_treino']} · Teste: {ativo['n_teste']}")
        c1, c2 = st.columns(2)
        c1.metric("ROC-AUC no teste", f"{ativo['metricas']['auc_teste']:.3f}")
        c2.metric("Precisão média", f"{ativo['metricas']['average_precision']:.3f}")
        st.caption(f"Prevalência na base: {ativo['prevalencia']:.2%}. O escore ponderado não é probabilidade clínica calibrada.")
        st.dataframe(pd.DataFrame(ativo["metricas"]["matriz_confusao"],
                    index=["Real: sem alarme/grave", "Real: alarme/grave"],
                    columns=["Previsto: sem alarme/grave", "Previsto: alarme/grave"]))
    if comparacao.exists():
        dados = json.loads(comparacao.read_text(encoding="utf-8"))
        st.subheader("Modelos SINAN")
        st.caption(f"{dados['alvo']} · Treino: {dados['n_treino']} · Teste: {dados['n_teste']} · Positivos no teste: {dados['positivos_teste']}")
        st.dataframe(pd.DataFrame([{k: r[k] for k in ("modelo", "auc_teste", "average_precision", "cv_ap", "limiar_validacao")}
                                   for r in dados["resultados"]]), hide_index=True)
        escolhido = st.selectbox("Modelo", [r["modelo"] for r in dados["resultados"]])
        r = next(item for item in dados["resultados"] if item["modelo"] == escolhido)
        st.write("Matriz de confusão [[TN, FP], [FN, TP]]", r["matriz_confusao"])
        st.line_chart(pd.DataFrame({"FPR": r["roc"]["fpr"], "TPR": r["roc"]["tpr"]}).set_index("FPR"))
        st.line_chart(pd.DataFrame({"Recall": r["pr"]["recall"], "Precis?o": r["pr"]["precision"]}).set_index("Recall"))
    else:
        st.info("Execute `python -m dengue.ml.compare --csv CAMINHO_DO_SINAN` para gerar a comparação.")
    if benchmark.exists():
        dados = json.loads(benchmark.read_text(encoding="utf-8"))
        st.subheader("Benchmark da aplicação")
        st.caption(f"{dados['n_casos']} casos · {dados['gerado_em']} · {dados['aviso']}")
        st.json(dados["metricas"])
        st.dataframe(pd.DataFrame(dados["casos"]), hide_index=True)
    else:
        st.info("Execute `python -m dengue.benchmark --casos CAMINHO_DOS_CASOS.jsonl` para avaliar o fluxo.")
    st.subheader("Componentes e fontes")
    st.write("Fontes e hashes dos documentos: `data/FONTES.md`.")
    st.stop()


@st.cache_resource(show_spinner="Iniciando componentes...")
def get_orquestrador():
    return criar_orquestrador()


try:
    orq = get_orquestrador()
except Exception as e:  # ex.: sem OPENAI_API_KEY
    st.error(f"Não foi possível iniciar a aplicação: {e}")
    if isinstance(e, ModuleNotFoundError):
        st.info("Instale as dependências com `python -m pip install -r requirements.txt` e reinicie.")
    elif "OPENAI_API_KEY" in str(e):
        st.info("Copie `.env.example` para `.env`, preencha `OPENAI_API_KEY` e reinicie.")
    else:
        st.info("Confira as configurações do `.env` e o status dos serviços usados pela aplicação.")
    st.stop()


def nova_sessao() -> None:
    estado = orq.nova_sessao()
    orq.iniciar(estado)
    st.session_state.estado = estado
    st.session_state.resultado = None
    st.session_state.etapa = "inicio"


if "estado" not in st.session_state:
    nova_sessao()

if "etapa" not in st.session_state:
    st.session_state.etapa = "resultado" if st.session_state.estado.concluida else "coleta"

estado = st.session_state.estado

# ----------------------------- cabeçalho ---------------------------------- #
st.title("🩺 Avaliação inicial de suspeita de dengue")
st.warning(
    f"**{config.AVISO_CURTO}** Em caso de emergência, procure um serviço de saúde ou ligue **192 (SAMU)**. "
    "Não informe nome, CPF ou endereço."
)

with st.sidebar:
    st.header("Sobre")
    st.write(
        "Um agente conversa com você, outro classifica o caso com regras do protocolo do Ministério da Saúde, "
        "outro busca orientações em documentos oficiais (RAG) e outro monta o relatório."
    )
    if st.button("🔄 Nova conversa", use_container_width=True):
        nova_sessao()
        st.rerun()
    if st.session_state.etapa == "coleta" and not estado.concluida and st.button("⏹️ Encerrar e revisar respostas", use_container_width=True):
        orq.encerrar_agora(estado)
        st.session_state.etapa = "revisao"
        st.rerun()
    with st.expander("Status dos componentes"):
        for nome, valor in orq.status().items():
            st.write(f"**{nome}:** {valor}")

# ------------------------------ jornada ---------------------------------- #
etapa = st.session_state.etapa
if estado.interrompida and etapa != "resultado":
    etapa = st.session_state.etapa = "resultado"

if etapa == "inicio":
    st.header("Antes de começar")
    st.write("Vamos organizar seus sintomas e informações de saúde para gerar um relatório que você pode levar ao atendimento.")
    st.warning("Se você tem dificuldade para respirar, desmaio, sangramento importante ou confusão, procure atendimento imediatamente. Ligue 192 (SAMU) em caso de emergência.")
    st.write("Não informe nome, CPF ou endereço. Você pode encerrar a conversa e gerar um relatório parcial.")
    if st.button("Começar avaliação", use_container_width=True):
        st.session_state.etapa = "coleta"
        st.rerun()

if etapa == "coleta":
    secoes = list(dict.fromkeys(p.secao for p in PERGUNTAS))
    atual = next((p.secao for p in PERGUNTAS if p.id == estado.atual), secoes[-1])
    indice = secoes.index(atual)
    st.caption(f"Etapa {indice + 1} de {len(secoes)}: {atual.capitalize()}")
    st.progress((indice + 1) / len(secoes))
    for m in estado.mensagens:
        with st.chat_message(m.role):
            st.markdown(m.content)
    texto = st.chat_input("Digite sua resposta; você também pode dizer ‘não sei’")
    if texto:
        with st.spinner("Entendendo sua resposta..."):
            orq.turno(estado, texto)
        st.session_state.etapa = "resultado" if estado.interrompida else "revisao" if estado.concluida else "coleta"
        st.rerun()

if etapa == "revisao":
    st.header("Revise suas respostas")
    st.write("Confira o que foi entendido. **Não informado** é diferente de **não**.")
    alteracoes = {}
    with st.form("revisao"):
        for grupo in GRUPOS_DADOS:
            with st.expander(grupo.replace("_", " ").capitalize(), expanded=grupo == "sinais_alerta"):
                sub = getattr(estado.dados, grupo)
                for campo in type(sub).model_fields:
                    caminho = f"{grupo}.{campo}"
                    valor = getattr(sub, campo)
                    rotulo = ROTULOS.get(caminho, campo.replace("_", " ").capitalize())
                    if isinstance(valor, Resposta):
                        opcoes = ["nao_informado", "sim", "nao"]
                        alteracoes[caminho] = st.selectbox(
                            rotulo, opcoes, index=opcoes.index(valor.value),
                            format_func=lambda x: {"nao_informado": "Não informado", "sim": "Sim", "nao": "Não"}[x],
                            key=f"rev_{caminho}",
                        )
                    else:
                        alteracoes[caminho] = st.text_input(
                            rotulo, value=str(valor) if valor is not None else "", key=f"rev_{caminho}"
                        ).strip()
        confirmar = st.form_submit_button("Confirmar e ver resultado", use_container_width=True)
    if confirmar:
        try:
            estado.dados = aplicar_revisao(estado.dados, alteracoes)
        except ValueError as exc:
            st.error(str(exc))
        else:
            estado.interrompida = verificar_seguranca(estado.dados).interromper
            st.session_state.resultado = None
            st.session_state.etapa = "resultado"
            st.rerun()

# ------------------------------ resultado --------------------------------- #
if etapa == "resultado":
    if st.session_state.get("resultado") is None:
        with st.spinner("Analisando o caso, consultando documentos e montando o relatório..."):
            try:
                st.session_state.resultado = orq.executar(estado)
            except Exception:
                st.error("Não foi possível gerar o resultado agora. Suas respostas continuam nesta sessão.")
                if st.button("Tentar novamente"):
                    st.rerun()
                if st.button("Voltar à revisão"):
                    st.session_state.etapa = "revisao"
                    st.rerun()
                st.stop()
    r = st.session_state.resultado

    st.divider()
    if r.interrompido:
        st.error("Procure atendimento médico agora. Foram relatados sinais de alerta.")
        if r.mensagem_urgente:
            st.markdown(r.mensagem_urgente)
    else:
        g = r.analise.classificacao.grupo.value
        st.success("Procure uma unidade de saúde para avaliação presencial.")
        st.write("Esta avaliação organiza o que você informou; não confirma nem descarta dengue.")
    if r.seguranca.nao_respondidos:
        st.warning(f"{len(r.seguranca.nao_respondidos)} sinal(is) de alerta ficaram sem resposta. Se perceber algum deles, procure atendimento imediatamente.")
    if r.analise.classificacao.dados_incompletos:
        with st.expander("Informações importantes não respondidas"):
            for item in r.analise.classificacao.dados_incompletos:
                st.write(f"- {item}")
    if any(e.startswith("Armazenamento falhou") for e in r.etapas):
        st.warning("O resultado foi gerado, mas não foi possível salvar esta sessão. Baixe o relatório se quiser guardá-lo.")

    aba_orient, aba_rel = st.tabs(["Orientações", "Relatório"])

    with aba_orient:
        o = r.orientacoes
        if o.aviso:
            st.info(o.aviso)
        for it in o.orientacoes:
            ref = f" _(ref. {', '.join(map(str, it.refs))})_" if it.refs else ""
            st.markdown(f"- {it.texto}{ref}")
        if o.quando_procurar_atendimento:
            st.markdown("**Procure atendimento se houver:**")
            for it in o.quando_procurar_atendimento:
                ref = f" _(ref. {', '.join(map(str, it.refs))})_" if it.refs else ""
                st.markdown(f"- {it.texto}{ref}")
        if o.referencias:
            st.markdown("**Referências**")
            for ref in o.referencias:
                pg = f", p. {ref.pagina}" if ref.pagina else ""
                st.caption(f"{ref.numero}. {ref.fonte}{pg}")

    with aba_rel:
        st.download_button(
            "⬇️ Baixar relatório (.md)",
            data=r.relatorio_md,
            file_name=f"relatorio_dengue_{r.sessao_id[:8]}.md",
            mime="text/markdown",
        )
        st.markdown(r.relatorio_md)

    if not r.interrompido:
        with st.expander("Como o sistema classificou este caso (experimental)"):
            st.write(f"Grupo {g}: {DESCRICAO_GRUPOS[g]}")
            st.caption("A classificação definitiva exige avaliação por profissional de saúde.")
            st.write(r.analise.resumo)
            if r.analise.arvore:
                st.caption("O escore estatístico do XGBoost não é probabilidade clínica individual.")
    if st.button("Iniciar nova avaliação", use_container_width=True):
        nova_sessao()
        st.rerun()
