# Middleware is a mechanism that allows us to intercept, monitor, modify, or control an AI agent's
# execution at different stages of its lifecycle, such as before and after model calls and tool execution.

# It helps implement logging, validation, transformations, error handling, security checks, and human approval.
# Middleware lifecycle hooks

# Hook	Definition
# before_agent	Executes before the agent starts processing a request.
# before_model	Executes before the agent sends messages to the LLM.
# after_model	Executes after the LLM returns a response.
# before_tool	Executes before a tool is called.
# after_tool	Executes after a tool returns its result.
# after_agent	Executes after the agent finishes processing.

from dotenv import load_dotenv
import os

load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")


# SummarizationMiddleware is built-in LangChain middleware that summarizes older conversation messages when the
# conversation becomes too long, helping manage token usage and the LLM's context window.
# trigger: Defines when summarization should start (e.g., when the conversation reaches a token limit).
# keep: Defines how much recent conversation history to retain after summarization (e.g., the latest 10 messages).

from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.messages import HumanMessage, SystemMessage

agent = create_agent(
    model="google_genai:gemini-3.5-flash-lite",
    checkpointer=InMemorySaver(),
    middleware=[
        SummarizationMiddleware(
            model="google_genai:gemini-3.5-flash-lite",
            trigger=("messages", 10),
            keep=("messages", 4),
        )
    ],
)


config = {"configurable": {"thread_id": "test-1"}}

# Sample / alternative test data
questions = [
    "What is 2+2?",
    "What is 10*5?",
    "What is 100/4?",
    "What is 15-7?",
    "What is 3*3?",
    "What is 4*4?",
]

# for q in questions:
#     response = agent.invoke({"messages": [HumanMessage(content=q)]}, config)
#     print(f"Messages: {response}")
#     print(f"Messages count: {len(response['messages'])}")


# Human-in-the-Loop (HITL) Middleware: Pauses an agent's execution when human intervention is required, '
# 'such as before executing a sensitive tool call. The agent waits for the human's response (approve, reject, or modify),
# and then continues execution based on that decision.

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command


def read_email_tool(email_id: str) -> str:
    """Mock function to read an email by its ID."""
    return f"Email content for ID: {email_id}"


def send_email_tool(recipient: str, subject: str, body: str) -> str:
    """Mock function to send an email."""
    return f"Email sent to {recipient} with subject '{subject}'"


agent = create_agent(
    model="google_genai:gemini-3.5-flash-lite",
    tools=[read_email_tool, send_email_tool],
    checkpointer=InMemorySaver(),
    middleware=[
        HumanInTheLoopMiddleware(
            interrupt_on={
                "send_email_tool": {
                    "allowed_decisions": ["approve", "edit", "reject"],
                },
                "read_email_tool": False,
            }
        )
    ],
)

config = {"configurable": {"thread_id": "test-approve"}}

result = agent.invoke(
    {
        "messages": [
            HumanMessage(
                content="Send email to john@test.com with subject 'Hello' and body 'How are you?'"
            )
        ]
    },
    config=config,
)

if "__interrupt__" in result:
    print("⏸️ Paused! Approving...")

    result = agent.invoke(
        Command(
            resume={
                "decisions": [
                    {"type": "approve"},
                ]
            }
        ),
        config=config,
    )
    
    print(f"✅ Result: {result['messages'][-1].content}")
