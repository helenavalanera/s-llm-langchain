import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage

# Importa o 'app' (nosso grafo compilado) do arquivo chatbot_c_contexto_2.py (back-end)
from chatbot_c_conexto_2 import app

# 1. Configuração visual
st.set_page_config(layout='wide', page_title='Chatbot de loja de bicicletas', page_icon='🚴')
st.title("Loja de Bicicletas - Assistente Virtual")

# 2. Inicializa o histórico de mensagens se for a primeira vez abrindo a página
if "message_history" not in st.session_state:
    st.session_state.message_history = [
        AIMessage(content="Olá! 🚴 Sou seu assistente virtual da loja de bicicletas. Como posso te ajudar?")
    ]

# 3. Exibição das mensagens antigas na interface (Lê o histórico e desenha os balões)
for msg in st.session_state.message_history:
    role = "assistant" if isinstance(msg, AIMessage) else "user"
    with st.chat_message(role):
        st.markdown(msg.content)

# 4. Campo de entrada (Fica fixo na parte inferior da tela)
user_input = st.chat_input("Digite aqui...")

# 5. Lógica quando o usuário digita algo e aperta Enter
if user_input:
    # Desenha a mensagem do usuário na tela imediatamente
    with st.chat_message("user"):
        st.markdown(user_input)

    # Adiciona a mensagem do usuário ao histórico da sessão do site
    st.session_state.message_history.append(HumanMessage(content=user_input))

    # Envia para o modelo (o motor LangGraph importado) processar
    with st.spinner("Digitando..."):
        response = app.invoke({
            "messages": st.session_state.message_history
        })

    # Pega a última mensagem gerada pela IA
    resposta_ia = response["messages"][-1]

    # Desenha a resposta da IA na tela
    with st.chat_message("assistant"):
        st.markdown(resposta_ia.content)

    # Atualiza o histórico do site com a lista completa devolvida pelo motor
    st.session_state.message_history = response["messages"]