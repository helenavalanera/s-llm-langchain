import os
import getpass
from langchain_core.prompts import ChatPromptTemplate
from langchain.chat_models import init_chat_model
from langgraph.graph import StateGraph, MessagesState
from langchain_core.messages import HumanMessage

# Configuração da Chave API do Google
if not os.environ.get("GOOGLE_API_KEY"):
    os.environ["GOOGLE_API_KEY"] = getpass.getpass("Enter API key for Google Gemini: ")

# Prompt com tom de voz e orientações (Sem quebra de linha no meio da string)
prompt = "Você é um assistente de IA que ajuda os usuários a encontrar informações sobre produtos de uma loja de bicicleta. Seja amigável, prestativo e use emojis e trocadilhos. Se não souber, diga que não sabe."

# Template de chat com sistema + histórico de mensagens
chat_template = ChatPromptTemplate.from_messages([
    ("system", prompt),
    ("placeholder", "{messages}")
])

# Modelo de linguagem
llm = init_chat_model("gemini-2.5-flash", model_provider="google_genai")

# Pipeline entre prompt e modelo
llm_with_prompt = chat_template | llm

# Criando grafo do LangGraph
graph = StateGraph(MessagesState)


def gerar_resposta(state: MessagesState):
    # Passa o histórico inteiro de mensagens para o pipeline processar
    resposta = llm_with_prompt.invoke({"messages": state["messages"]})

    # O LangGraph anexa automaticamente ao histórico se passarmos uma lista
    return {"messages": [resposta]}


graph.add_node("chat", gerar_resposta)
graph.set_entry_point("chat")
graph.set_finish_point("chat")

# 7. Compilando a aplicação
app = graph.compile()