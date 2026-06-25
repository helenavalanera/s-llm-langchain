import os
import getpass
from langchain_core.prompts import ChatPromptTemplate
from langchain.chat_models import init_chat_model
from langgraph.graph import StateGraph

# 1. Configuração da Chave API do Google
if not os.environ.get("GOOGLE_API_KEY"):
    os.environ["GOOGLE_API_KEY"] = getpass.getpass("Enter API key for Google Gemini: ")

# 2. Prompt com variáveis de contexto
template = """
Responda a pergunta abaixo com base no contexto fornecido. Se a pergunta não puder ser respondida com o contexto, diga que não sabe. Seja amigável e útil.:
{contexto}
{pergunta}

Answer:
"""

# Template de prompt estruturado
chat_com_contexto_template = ChatPromptTemplate.from_template(template)

# 3. LLM
llm = init_chat_model("gemini-2.5-flash", model_provider="google_genai")

# 4. Pipeline do modelo com prompt
qna_chain = chat_com_contexto_template | llm


# 5. Estado da aplicação (Padronizado tudo em Português para bater com o Template)
class State(dict):
    pergunta: str
    contexto: list
    resposta: str


# 6. Função de geração de resposta
def generate(state: State):
    # Ajustado de doc["page_content"] para doc.page_content (Padrão LangChain)
    docs_content = "\n\n".join(doc.page_content for doc in state["contexto"])

    # As chaves aqui agora batem 100% com o {pergunta} e {contexto} do template
    response = qna_chain.invoke({
        "pergunta": state["pergunta"],
        "contexto": docs_content
    })

    return {"resposta": response.content}

# 7. Grafo da aplicação (LangGraph)
grafo = StateGraph(State)
grafo.add_node("generate", generate)
grafo.set_entry_point("generate")
grafo.set_finish_point("generate")

# Compilando a aplicação
app = grafo.compile()