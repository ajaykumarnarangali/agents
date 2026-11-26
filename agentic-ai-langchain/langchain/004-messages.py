# Context: The information provided to the AI to generate a relevant response, including the current prompt, 
#          instructions, and previous conversation history.
# Message: A single unit of conversation containing information sent to or received from the AI.

# message parts are --->

# Role: Identifies who sent the message, such as system, human, tool ,or assistant.
# Content: The actual data or text inside the message.
# Metadata: Additional information about a message, such as message ID, token usage, response details, or tool-call information.

from dotenv import load_dotenv
import os
from langchain.chat_models import init_chat_model
from langchain.tools import tool

load_dotenv()

os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")
model = init_chat_model("groq:openai/gpt-oss-20b")

# invoke() sends the user input (HumanMessage) to the AI model.
# The model returns an AIMessage containing its response.
# response = model.invoke("How are you?")


from langchain.messages import HumanMessage, SystemMessage

messages = [
    SystemMessage(content="You are a helpful assistant."),
    HumanMessage(content="What is Python? in one line")
]

response = model.invoke(messages)
print(response.content)
