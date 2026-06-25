import streamlit as st
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.messages import AIMessage, HumanMessage

# Importando o motor que criamos no arquivo anterior
from chatbot_c_stream import app

st.set_page_config(layout='wide', page_title='Chatbot de loja de bicicletas', page_icon='🚴')
st.title("Loja de Bicicletas - Assistente Virtual 🚴")

# 1. Histórico de conversa
if 'message_history' not in st.session_state:
    st.session_state.message_history = [
        AIMessage(
            content="Olá! Sou um assistente virtual. Faça o upload de um catálogo em PDF ou me faça uma pergunta direta!")
    ]

# 2. Upload de arquivo PDF
uploaded_file = st.file_uploader("Faça o upload de um PDF para análise", type=["pdf"])

# Lista vazia para guardar os documentos (caso nenhum arquivo seja enviado)
documentos_pdf = []

if uploaded_file is not None:
    # Salva o arquivo temporariamente na pasta para o LangChain conseguir ler
    with open("temp.pdf", "wb") as f:
        f.write(uploaded_file.read())

    # Usa o PyPDFLoader para extrair os dados do PDF salvo
    loader = PyPDFLoader("temp.pdf")
    documentos_pdf = loader.load()
    st.success("PDF carregado com sucesso! A IA já consegue ler o documento.")

# 3. Exibição da conversa antiga
for message in st.session_state.message_history:
    role = "assistant" if isinstance(message, AIMessage) else "user"
    with st.chat_message(role):
        st.markdown(message.content)

# 4. Entrada de usuário
user_input = st.chat_input("Digite aqui...")

if user_input:
    # Mostra a mensagem do usuário na tela imediatamente
    with st.chat_message("user"):
        st.markdown(user_input)

    st.session_state.message_history.append(HumanMessage(content=user_input))

    # Envia os dados para o motor LangGraph
    with st.chat_message("assistant"):
        # Ela lê o fluxo do LangGraph e entrega sílaba por sílaba
        def fluxo_de_resposta():
            # O stream_mode="messages" devolve uma tupla com o pedaço da mensagem e metadados
            for msg_chunk, metadata in app.stream({'pergunta': user_input,
                                                   'contexto': documentos_pdf},
                                                  stream_mode="messages"):
                # Garante que só vamos imprimir o texto da IA (evitando pedaços vazios)
                if msg_chunk.content:
                    yield msg_chunk.content

        ## O st.write_stream consome a nossa função e já devolve o texto final completo no final da animação!
        resposta_texto_completo = st.write_stream(fluxo_de_resposta())


        # Salva a resposta no histórico da sessão
        st.session_state.message_history.append(AIMessage(content=resposta_texto_completo))