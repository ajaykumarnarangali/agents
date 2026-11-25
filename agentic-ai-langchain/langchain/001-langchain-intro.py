
from dotenv import load_dotenv
import os
import time

from langchain.agents import create_agent

# Load environment variables
load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise ValueError("GOOGLE_API_KEY not found in .env file")


# Define weather tool
def get_weather(city: str) -> str:
    """Get weather information for a given city."""
    print(f"Weather tool called for: {city}")
    return f"The weather in {city} is sunny."


agent = create_agent(
    model="google_genai:gemini-3.5-flash-lite",
    tools=[get_weather],
    system_prompt="You are a helpful assistant."
)

response = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "What is the weather in New York?"
        }
    ]
})

print(response["messages"][-1].content)
