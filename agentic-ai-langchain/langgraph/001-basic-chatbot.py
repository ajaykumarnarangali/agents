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
from langgraph.checkpoint.memory import (
    MemorySaver,
)  # adding memory to this, because once flow completed it didnt remember the chat

memory = MemorySaver()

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


# graph_builder.add_node("llmchatbot", chatbot)
# # default tool node name
# graph_builder.add_node("tools", ToolNode(tools))

# graph_builder.add_edge(START, "llmchatbot")
# graph_builder.add_conditional_edges("llmchatbot", tools_condition)
# # graph_builder.add_edge("llmchatbot", END) before ReAct
# graph_builder.add_edge("tools", "llmchatbot")

# graph = graph_builder.compile(checkpointer=memory)

# from IPython.display import Image, display

# try:
#     png_data = graph.get_graph().draw_mermaid_png()
#     with open("chatbot_ReAct_architecture.png", "wb") as f:
#         f.write(png_data)

#     print("Graph saved as graph.png")
# except Exception as e:
#     print(f"Graph visualization failed: {e}")

# config = {
#     "configurable": {"thread_id": "1"}
# }  # here memory is stored based on thread id
# result = graph.invoke(
#     {"messages": [HumanMessage(content="Hi, my name is Ajay")]}, config=config
# )

# print(result["messages"][-1].content)

# result = graph.invoke(
#     {"messages": [HumanMessage(content="What is my name?")]}, config=config
# )

# last_message = next(
#     msg
#     for msg in reversed(result["messages"])
#     if isinstance(msg, AIMessage) and not msg.tool_calls
# )

# print(last_message.content)

# The model breaks down the given prompt into multiple tasks. For example, the first task is to get the weather in Calicut,
# so it makes a tool call.
# In our current architecture, after the tool call, the workflow ends. But instead, we need to send the tool result back to the
# model so it can process the remaining tasks and make additional tool calls if necessary.
# Finally, once all tasks are completed, the model generates a combined summary as the final response.

# We call this type of architecture the ReAct (Reasoning + Acting) architecture.

# ReAct has three main components:
# 1. Reasoning (Thought): The LLM decides what needs to be done next.
# 2. Acting (Action): The agent performs an action, such as calling a tool.
# 3. Observation: The agent receives and examines the tool's result.


# Memory in AI
# Definition:
# Memory in AI is a mechanism that allows an AI application to store important information from previous interactions
# and retrieve relevant information when processing a new user prompt.

# Main points
# 1. Storage: Store useful information from previous interactions in a separate storage system (database or vector database).
# 2. Extraction: Identify and save important information rather than storing every message as memory.
# 3. Retrieval: When a new prompt arrives, retrieve only the memories relevant to that prompt using similarity search,
#               keyword search, etc.
# 4. Context construction: Construct a new context for the current prompt using retrieved memories.
# 5. LLM processing: Pass the constructed context and current prompt to the LLM to generate a response.
# 6. Persistence: Memory can retain useful information across multiple conversations and application restarts.

# Important distinction
# We don't need to maintain and pass the entire message history as context for every new prompt.
# Instead, we retrieve only the relevant information from memory and construct a new context for the current prompt.


# ---- STREAMING ----

streamMemory = MemorySaver()


def superBot(state: State):
    response = llm.invoke(state["messages"])
    return {"messages": [response]}


streamGraph = StateGraph(State)

streamGraph.add_node("Superbot", superBot)

streamGraph.add_edge(START, "Superbot")
streamGraph.add_edge("Superbot", END)

streamGraphBuilder = streamGraph.compile(checkpointer=streamMemory)


config = {
    "configurable": {"thread_id": "1"}
}  # here memory is stored based on thread id
# response = streamGraphBuilder.stream(
#     {"messages": [HumanMessage(content="Explain how the internet works.")]},
#     config=config,
#     stream_mode="messages",
# )

# for message_chunk, metadata in response:
#     if message_chunk.content:
#         print(message_chunk.content, end="", flush=True)


# ---- Human In the Loop (HITL) ----
# A mechanism in which an AI workflow pauses at selected points to obtain human feedback,
# approval, correction, or decisions before continuing its execution.

# -interrupt(): Pauses graph execution at a specific point and requests human input or feedback.
# - Command: Used to control graph execution, including resuming an interrupted graph by passing
#            the human's response through Command(resume=...).

from langgraph.types import Command, interrupt

tavily = TavilySearch(max_results=2)


@tool
def human_assistance(query: str) -> str:
    """Request assistance from a human."""
    human_response = interrupt({"query": query})
    return human_response["data"]


tools = [tavily, human_assistance]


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
# graph_builder.add_edge("llmchatbot", END) before ReAct
graph_builder.add_edge("tools", "llmchatbot")

graph = graph_builder.compile(checkpointer=memory)

user_input = "I need some expert guidance for building an AI agent. Could you request assistance for me?"
# user_input="Search the web for the latest LangGraph tutorials and documentation using the Tavily search tool. Find useful resources for learning LangGraph, including tool calling, Human-in-the-Loop, and agent workflows. Summarize the search results."
config = {"configurable": {"thread_id": "1"}}

human_response = (
    "We, the experts are here to help! We'd recommend you check out LangGraph to build your agent."
    " It's much more reliable and extensible than simple autonomous agents."
)
events = graph.stream(
    {"messages": [HumanMessage(content=user_input)]},
    config,
    stream_mode="values",
)

for event in events:
    if "messages" in event:
        event["messages"][-1].pretty_print()

human_command = Command(resume={"data": human_response})

events = graph.stream(
    human_command,
    config,
    stream_mode="values",
)
for event in events:
    if "messages" in event:
        event["messages"][-1].pretty_print()


# Here, interrupt() pauses the execution and collects feedback from the human. Using Command(resume=...),
# LangGraph resumes the previous execution from the point where it was interrupted.