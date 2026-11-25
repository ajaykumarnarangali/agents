from dotenv import load_dotenv
import os
from langchain.chat_models import init_chat_model
from langchain.tools import tool

load_dotenv()

os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")
model = init_chat_model("groq:openai/gpt-oss-20b")


@tool
def get_weather(city: str) -> str:
    """Get weather information for a given city."""
    print(f"Weather tool called for: {city}")
    return f"The weather in {city} is sunny."

tools = {
    "get_weather": get_weather
}


model_bind_with_tools = model.bind_tools([get_weather])
response = model_bind_with_tools.invoke("What is current weather in new york")

if len(response.tool_calls) > 0:
    for tool_call in response.tool_calls:
        tool_function = tools[tool_call["name"]]
        tool_function.invoke(tool_call["args"])
