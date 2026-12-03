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
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_tavily import TavilySearch
from langgraph.prebuilt import ToolNode, tools_condition
from datetime import datetime
from langchain.tools import tool

tavily = TavilySearch(max_results=2)


@tool
def get_current_date() -> str:
    """Get today's current date."""
    return datetime.now().strftime("%Y-%m-%d")


tools = [tavily, get_current_date]


llm = init_chat_model("groq:openai/gpt-oss-20b")
llm_with_tools = llm.bind_tools(tools)


def chatbot(state: State):
    response = llm_with_tools.invoke(state["messages"])
    return {"messages": [response]}


graph_builder.add_node("llmchatbot", chatbot)
# default tool node name
graph_builder.add_node("tools", ToolNode(tools))

graph_builder.add_edge(START, "llmchatbot")
graph_builder.add_conditional_edges("llmchatbot", tools_condition)
graph_builder.add_edge("llmchatbot", END)

graph = graph_builder.compile()

# from IPython.display import Image, display

# try:
#     png_data = graph.get_graph().draw_mermaid_png()
#     with open("chatbot_with_tool_node.png", "wb") as f:
#         f.write(png_data)

#     print("Graph saved as graph.png")
# except Exception as e:
#     print(f"Graph visualization failed: {e}")

result = graph.invoke(
    {
        "messages": [
            SystemMessage(content="""
            You are an assistant with access to tools.

            If the user asks for both weather and today's date,
            you MUST call both:
            1. tavily_search
            2. get_current_date
        """),
            HumanMessage(
                content="What is the current weather in Calicut, Kerala, and what is today's date?"
            ),
        ]
    }
)

for message in result["messages"]:
    if isinstance(message, AIMessage) and message.tool_calls:
        print(message.tool_calls)
