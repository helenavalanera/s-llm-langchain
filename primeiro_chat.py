import streamlit as st
import os
from langchain.chat_models import init_chat_model

# AJUSTE DA VARIÁVEL DE AMBIENTE
os.environ["GOOGLE_API_KEY"] = "SUA_CHAVE_VALIDA_AQUI"

# Título da aplicação
st.title("Chat com IA usando LangChain")

# Caixa de texto para o prompt
prompt = st.text_area("Escreva a sua dúvida que eu lhe direi a resposta...")

# Botão para enviar a pergunta
if st.button("Send a question"):
    if prompt:
        # AJUSTE DO MOTOR: Trocando OpenAI pelo Gemini
        llm = init_chat_model("gemini-2.5-flash", model_provider="google_genai")

        # AJUSTE DA CHAMADA: Modelos de chat modernos usam .invoke() e retornam um objeto
        resposta_completa = llm.invoke(prompt)

        st.write("**Resposta:**", resposta_completa.content)
    else:
        st.warning("Digite uma pergunta antes de enviar.")