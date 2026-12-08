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
from dengue.ui_style import STYLE

st.set_page_config(page_title="Avaliação inicial de suspeita de dengue", page_icon="✳", layout="centered")
st.html(STYLE)

with st.container(key="brand-bar"):
    st.html('''<div class="brand" aria-label="Avaliação inicial de suspeita de dengue">
      <span class="brand-mark" aria-hidden="true">✳</span>
      <span><span class="brand-name">Avaliação inicial de suspeita de dengue</span><br><span class="brand-sub">Sintomas, sinais de alerta e relatório</span></span>
    </div>''')


pagina = st.sidebar.radio("Área", ["Triagem", "Avaliação técnica"])
if pagina == "Avaliação técnica":
    st.html('<p class="eyebrow">Transparência do projeto</p><h1 class="section-heading">Avaliação técnica</h1><p class="section-copy">Métodos, resultados experimentais e estado dos componentes.</p>')
    st.caption("Os resultados não representam validação clínica nem risco individual.")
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
    st.error("Não foi possível iniciar a avaliação.")
    if isinstance(e, ModuleNotFoundError):
        st.info("Instale as dependências com `python -m pip install -r requirements.txt` e reinicie.")
    elif "OPENAI_API_KEY" in str(e):
        st.info("No Streamlit Community Cloud, abra **Manage app → Settings → Secrets** e adicione `OPENAI_API_KEY = \"sua-chave\"` como chave raiz. Salve e reinicie o app. Localmente, configure a chave no `.env`.")
    else:
        st.info("Confira as configurações do app e o status dos serviços usados pela avaliação.")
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

with st.sidebar:
    st.html('<p class="eyebrow">Sobre a avaliação</p><p class="sidebar-note">Responda no seu ritmo. Ao final, você poderá revisar as respostas e levar um relatório ao atendimento.</p>')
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
    st.html('<p class="sidebar-small">Protótipo acadêmico. Esta ferramenta não faz diagnóstico nem substitui avaliação médica.</p>')

# ------------------------------ jornada ---------------------------------- #
etapa = st.session_state.etapa
if estado.interrompida and etapa != "resultado":
    etapa = st.session_state.etapa = "resultado"

if etapa == "inicio":
    st.html('''<span class="hero-kicker"><i aria-hidden="true"></i> Um espaço para começar com clareza</span>
      <p class="eyebrow">Cuide-se com informação</p>
      <h1 class="hero-title">Entenda seus sintomas. <em>Saiba quando buscar ajuda.</em></h1>
      <p class="hero-copy">Uma conversa simples para organizar o que você está sentindo e preparar um relatório que pode acompanhar você no atendimento.</p>''')
    st.html('<div class="urgent-inline"><b>Precisa de ajuda agora?</b> Dificuldade para respirar, desmaio, sangramento importante ou confusão exigem atendimento imediato. Em uma emergência, ligue <b>192 (SAMU)</b>.</div>')
    with st.container(key="main-cta"):
        if st.button("Começar avaliação", type="primary", use_container_width=True):
            st.session_state.etapa = "coleta"
            st.rerun()
    st.html('<div class="trust-strip"><span>✦ Sem nome ou CPF</span><span>✦ Você pode parar quando quiser</span><span>✦ Relatório para download</span></div>')
    st.html('''<div class="intro-panel"><h3>Como funciona</h3><div class="intro-list">
      <div class="intro-item"><b>01 · Conte o que sente</b><span>Responda às perguntas com suas palavras.</span></div>
      <div class="intro-item"><b>02 · Revise com calma</b><span>Confira as informações antes do resultado.</span></div>
      <div class="intro-item"><b>03 · Leve seu relatório</b><span>Use o resumo para conversar com um profissional.</span></div>
    </div></div>''')
    st.caption(config.AVISO_CURTO)

if etapa == "coleta":
    secoes = list(dict.fromkeys(p.secao for p in PERGUNTAS))
    atual = next((p.secao for p in PERGUNTAS if p.id == estado.atual), secoes[-1])
    indice = secoes.index(atual)
    st.html(f'<p class="step-label">Etapa {indice + 1} de {len(secoes)}</p><h1 class="section-heading">Vamos por partes</h1><p class="section-copy">Responda do seu jeito. Se não souber alguma resposta, pode dizer “não sei”.</p><span class="section-tag">{atual.capitalize()}</span>')
    st.progress((indice + 1) / len(secoes))
    with st.container(key="chat-shell"):
        for m in estado.mensagens:
            with st.chat_message(m.role, avatar="🩺" if m.role == "assistant" else "👤"):
                st.markdown(m.content)
    texto = st.chat_input("Digite sua resposta; você também pode dizer ‘não sei’")
    if texto:
        with st.spinner("Entendendo sua resposta..."):
            orq.turno(estado, texto)
        st.session_state.etapa = "resultado" if estado.interrompida else "revisao" if estado.concluida else "coleta"
        st.rerun()

if etapa == "revisao":
    st.html('<p class="eyebrow">Quase pronto</p><h1 class="section-heading">Revise suas respostas</h1><p class="section-copy">Confira o que foi entendido. Você pode corrigir qualquer campo antes de continuar.</p>')
    st.info("“Não informado” é diferente de “não”. Sinais de alerta merecem atenção especial.")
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
        confirmar = st.form_submit_button("Confirmar e ver resultado", type="primary", use_container_width=True)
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

    st.html('<p class="eyebrow">Seu resumo</p><h1 class="section-heading">O que fazer agora</h1><p class="section-copy">Use estas informações para se orientar e conversar com um profissional de saúde.</p>')
    if r.interrompido:
        st.html('<div class="result-panel urgent"><p class="result-label">Atenção imediata</p><p class="result-title">Procure atendimento médico agora.</p><p class="result-copy">Você relatou um ou mais sinais de alerta. Não espere os sintomas passarem.</p></div>')
        st.error("Procure atendimento médico agora. Foram relatados sinais de alerta.")
        if r.mensagem_urgente:
            st.markdown(r.mensagem_urgente)
    else:
        g = r.analise.classificacao.grupo.value
        st.html('<div class="result-panel"><p class="result-label">Próximo passo</p><p class="result-title">Procure uma unidade de saúde para avaliação presencial.</p><p class="result-copy">Este resumo organiza o que você informou. Ele não confirma nem descarta dengue.</p></div>')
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
    with st.container(key="main-cta"):
        if st.button("Iniciar nova avaliação", use_container_width=True):
            nova_sessao()
            st.rerun()
