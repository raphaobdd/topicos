# Mapa de telas e fluxos — avaliação inicial de suspeita de dengue

**Status:** primeira versão implementada em `app.py`. Itens operacionais e clínicos pendentes estão indicados ao final.

## Premissa de público

A jornada principal atende uma pessoa com suspeita de dengue, em linguagem simples. A área de avaliação técnica atende banca, orientador ou equipe do projeto. As duas áreas devem ter navegação e linguagem próprias. A classificação A/B/C/D é um resultado experimental do sistema e deve aparecer com seus limites explícitos; a próxima ação para a pessoa vem primeiro.

Este é um protótipo acadêmico. Qualquer uso com pacientes reais depende de revisão clínica e de decisões sobre privacidade, consentimento e operação.

## Mapa de navegação

```mermaid
flowchart TD
    I[Início e limites do serviço] --> C[Coleta guiada]
    C --> R[Revisão das respostas]
    R --> P[Processamento]
    P --> O[Resultado e próxima ação]
    O --> D[Relatório]
    C --> A[Alerta: atendimento imediato]
    R --> A
    A --> D
    C --> F[Erro de processamento da resposta]
    F --> C
    P --> G[Resultado parcial: serviço indisponível]
    G --> D
    I --> T[Área de avaliação técnica]
    T --> M[Métricas dos modelos]
    T --> B[Benchmark do fluxo]
    T --> S[Estado dos componentes e fontes]
```

O alerta pode surgir em qualquer resposta, inclusive antes da seção específica de sinais de alerta. A tela de alerta interrompe imediatamente a jornada comum. A revisão agora antecede a análise no fluxo normal.

## Jornada de triagem

| Tela/estado | Conteúdo e ação principal | Regra de saída | Situação atual |
|---|---|---|---|
| **1. Início** | Explica finalidade e limites, aviso para não informar nome/CPF/endereço, chamada “Começar avaliação”. | Iniciar sessão. | Implementada; tempo estimado depende de medição real. |
| **2. Coleta guiada** | Uma pergunta por vez, seção atual, indicador de progresso por seção, resposta livre e ação “Encerrar e revisar respostas”. | Avança após resposta processada; verifica segurança a cada turno. | Implementada; botão específico para “não sei” e resumo em tempo real ainda pendentes. |
| **3. Revisão** | Agrupa respostas em identificação geral, evolução, sintomas, sinais de alerta, exames e histórico. Destaca “não informado” separadamente de “não”. Permite corrigir respostas e confirmar envio. | Reaplica regras de segurança à confirmação; leva ao processamento ou à orientação urgente. | Implementada com validação de dados. |
| **4. Processamento** | Mostra mensagem de espera; impede geração duplicada na mesma sessão. | Conclui ou apresenta erro recuperável. | Implementado com nova tentativa e volta à revisão; relatório parcial em falha continua pendente. |
| **5. Resultado** | Primeiro mostra a próxima ação, depois dados incompletos, orientações e fontes. Classificação experimental fica em seção secundária. | Abrir/baixar relatório ou iniciar nova sessão. | Hierarquia implementada; revisão editorial clínica pendente. |
| **6. Relatório** | Relatório para levar ao atendimento, com download. | Download ou nova sessão. | Aba e Markdown existentes; visualização e revisão editorial pendentes. |
| **Alerta imediato** | Mensagem objetiva “Procure atendimento agora”, sinais relatados e orientação de ligar 192 quando houver indício de gravidade. Botão para abrir/baixar relatório parcial. Sem classificação como manchete. | Encerra a coleta; gera relatório com o que foi registrado. | Interrupção e relatório parcial já existem. |

### Seções da coleta existentes

O roteiro atual tem cinco seções: identificação e informações gerais; início e evolução; sintomas comuns; sinais de alerta e exames; histórico e fatores de risco. O progresso deve usar essas seções, sem prometer porcentagem exata, pois respostas espontâneas podem preencher várias perguntas e algumas perguntas não se aplicam.

### Estados que cada tela precisa contemplar

| Estado | Comportamento esperado | Base existente / lacuna |
|---|---|---|
| **Sinal de alerta informado** | Interromper imediatamente, mostrar orientação urgente fixa e gerar relatório parcial. | Já implementado no orquestrador; testar também na futura edição de respostas. |
| **Dado essencial não informado** | Mostrar “não informado” na revisão e no resultado; explicar que reduz a confiança da avaliação. Nunca transformar ausência em “não”. | Modelo de dados triestado e classificação conservadora já existem. |
| **Resposta ambígua** | Pedir esclarecimento curto e manter a pergunta visível. | A coleta tenta esclarecer uma vez; a interface ainda não distingue bem esse estado. |
| **Falha do LLM durante a coleta** | Manter resposta digitada visível, permitir tentar novamente e oferecer encerramento com relatório parcial. Não avançar silenciosamente. | A coleta retorna mensagem de erro e mantém a pergunta; falta ação explícita de repetição. |
| **RAG vazio ou indisponível** | Mostrar orientações gerais fixas e aviso claro de que não houve consulta documental. | Fallback já existe. |
| **Modelo estatístico ausente** | Concluir a avaliação por regras e explicar que o modelo não participou. | Fallback já existe. |
| **Falha ao salvar sessão** | Mostrar resultado e informar, sem detalhes internos, que não foi salvo. | O fluxo continua, mas a falha aparece apenas nos detalhes técnicos. |
| **Falha na geração final** | Preservar dados da coleta; oferecer tentativa de processamento ou relatório parcial seguro. | Falta tratamento na interface para exceções do processamento final. |

## Área de avaliação técnica

| Tela | Conteúdo | Evidência atual / lacuna |
|---|---|---|
| **Visão geral** | Objetivo do protótipo, arquitetura, versão do modelo, origem e atualização das fontes, limites de uso. | Informações estão espalhadas no README e no status da sidebar. |
| **Métricas dos modelos** | Amostra, alvo, prevalência, ROC-AUC, precisão média, matriz de confusão com rótulos legíveis, comparação e limites de interpretação. | `models/*.metricas.json` e `models/comparacao.json` alimentam a página atual; gráficos e matriz precisam de contexto. |
| **Benchmark do fluxo** | Total de casos revisados, desempenho por etapa e por tipo de erro, casos de alerta perdidos, falhas de citação e versão do conjunto avaliado. | A tela lê `models/benchmark.json` se existir. O conjunto de casos revisados ainda não está pronto. |
| **Estado dos componentes e fontes** | LLM, RAG, modelo, banco, documentos indexados e data da última verificação, sem expor chaves ou dados sensíveis. | `orq.status()` mostra componentes; faltam verificação operacional e metadados de atualização. |

## Ordem de implementação sugerida

1. **Definir linguagem e hierarquia:** resultado orientado à próxima ação; avisos e limites compreensíveis; área técnica separada.
2. **Implementar os estados críticos:** alerta, falha de coleta, falha de geração final e sessão não salva com mensagens e ações claras.
3. **Adicionar revisão e correção:** preservar triestado, reaplicar segurança e impedir análise de dados desatualizados.
4. **Melhorar coleta e relatório:** progresso por seção, resumo do que foi entendido, relatório legível e acessibilidade em celular.
5. **Refinar avaliação técnica:** métricas contextualizadas, proveniência das fontes e benchmark com casos revisados.

## Critérios de aceite do redesenho

- Uma pessoa consegue identificar em poucos segundos **o que fazer agora** no resultado normal e no alerta.
- Um sinal de alerta relatado em qualquer ponto interrompe o fluxo antes de qualquer resultado comum.
- “Não informado” continua distinto de “não” em coleta, revisão, resultado e relatório.
- Se LLM, RAG, modelo ou banco falhar, a tela explica o efeito prático e preserva os dados já coletados.
- A área técnica mostra o alvo e os limites das métricas sem sugerir validação clínica.
- A jornada funciona em tela pequena, com leitura por teclado e textos compreensíveis sem depender de cor.

## Decisões pendentes antes da implementação completa

- Confirmar se a triagem será apresentada somente em demonstrações acadêmicas ou também a pessoas externas; isso muda consentimento, retenção e controles operacionais.
- Definir revisão clínica das mensagens, regras e relatório antes de uso fora de demonstração.
- Definir política de armazenamento e exclusão de sessões, já que o Supabase pode guardar mensagens e dados de saúde.
