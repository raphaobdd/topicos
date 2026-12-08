# Publicação do aplicativo

## Por que o build da Vercel falha

Este repositório contém um aplicativo **Streamlit** em `app.py`, executado com `streamlit run app.py`. A Vercel detecta `app.py` como uma função Python e procura nele um objeto ASGI/WSGI chamado `app` ou `application`, ou um `handler`. O arquivo não tem esse objeto porque o Streamlit usa seu próprio servidor e sessões interativas. Adicionar `app = ...` apenas para passar no build não publicaria a interface corretamente.

Para manter a interface atual, publique em uma plataforma que execute um processo Streamlit persistente. Para usar a Vercel, seria necessário criar uma interface web compatível com a Vercel e expor o fluxo Python por uma API; isso é uma migração de arquitetura, não uma configuração de entrypoint.

## Publicação com Streamlit Community Cloud

1. Acesse [share.streamlit.io](https://share.streamlit.io/) e selecione **Create app**.
2. Selecione `raphaobdd/topicos`, branch `main`, arquivo principal `app.py`. A raiz do projeto deve ser a pasta que contém `app.py` e `requirements.txt`.
3. Em **Advanced settings → Secrets**, preencha as chaves abaixo como valores raiz TOML (sem seção):

   ```toml
   OPENAI_API_KEY = "sua-chave"
   OPENAI_MODEL = "gpt-4.1-mini"
   ```

4. Se quiser RAG e persistência no Supabase, configure também:

   ```toml
   SUPABASE_URL = "https://seu-projeto.supabase.co"
   SUPABASE_SERVICE_KEY = "sua-chave-service-role"
   RAG_STORE = "supabase"
   ```

   O índice remoto precisa ser criado e alimentado previamente (`supabase_schema.sql` e `python -m dengue.rag.ingest --supabase`). Sem isso, o sistema usa orientações gerais de fallback. A chave `service_role` deve permanecer apenas nos secrets do servidor.

5. Clique em **Deploy** e confira os logs. No aplicativo, percorra um caso fictício sem alerta e outro com alerta. Não use dados identificáveis em demonstrações.

**Se o app já está publicado e mostra `OPENAI_API_KEY não configurada`:** abra o aplicativo no Streamlit Community Cloud, clique em **Manage app → Settings → Secrets** e adicione `OPENAI_API_KEY = "sua-chave"` na raiz do TOML, sem colchetes. Salve e reinicie o aplicativo. O `.env` do seu computador não é enviado ao Streamlit Cloud.

O arquivo local `.env` não é enviado ao GitHub. O arquivo `.streamlit/secrets.toml` também está ignorado pelo Git. As chaves raiz configuradas em Secrets ficam disponíveis como variáveis de ambiente para `dengue/config.py`.

## Limites atuais para publicação pública

O aplicativo é um protótipo acadêmico. Antes de coletar dados de pessoas reais, é necessário revisar regras e mensagens com profissional de saúde e definir consentimento, retenção e exclusão das sessões. Se o Supabase estiver configurado, o projeto salva dados de saúde e mensagens após a geração do resultado.

Referências: [runtime Python da Vercel](https://vercel.com/docs/functions/runtimes/python), [deploy no Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) e [gestão de secrets](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management).
