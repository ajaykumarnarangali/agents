from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import START, END, StateGraph
from langgraph.graph.message import add_messages

# here we create a structure and , Annotated give the metadata and the reducer add_messages is used for to say append
# rather than replace
# TypedDict defines the structure of the graph state.
# Annotated attaches metadata (the reducer) to the messages field.
# add_messages is the reducer that controls how message updates are applied.
# It merges new messages into the existing message history rather than simply replacing the list.


class State(TypedDict):
    messages: Annotated[list, add_messages]


graph_builder = StateGraph(State)


import os
from dotenv import load_dotenv

load_dotenv()

# from langchain_groq import ChatGroq
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage

llm = init_chat_model("groq:openai/gpt-oss-20b")

def chatbot(state: State):
    response = llm.invoke(state["messages"])
    return {"messages": [response]}

graph_builder.add_node("llmchatbot",chatbot)

graph_builder.add_edge(START,"llmchatbot")
graph_builder.add_edge("llmchatbot",END)

graph=graph_builder.compile()

# from IPython.display import Image, display

# try:
#     png_data = graph.get_graph().draw_mermaid_png()
#     with open("graph.png", "wb") as f:
#         f.write(png_data)

#     print("Graph saved as graph.png")
# except Exception as e:
#     print(f"Graph visualization failed: {e}")

result = graph.invoke({
    "messages": [HumanMessage(content="What is my Name")]
})

print(result)
