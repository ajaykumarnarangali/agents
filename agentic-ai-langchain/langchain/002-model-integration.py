from dotenv import load_dotenv
import os
from langchain.chat_models import init_chat_model

load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")

model = init_chat_model("google_genai:gemini-3.5-flash-lite")

# response = model.invoke("What is Python?")

# print(response.content)

# - Batch: Processing multiple inputs together as a group instead of processing them one by one.
# responses = model.batch([
#     "Explain Python in single sentense",
#     "Explain Java in single sentense",
#     "Explain C++ int sindle sentense"
# ],
# config={"max_concurrency": 2})
# print(responses)


# - Streaming: Receiving the model's response continuously in small chunks instead of waiting for the complete response.


# stream = model.stream("Explain Python in single sentense")
# stream = model.stream("Explain Python")

# for chunk in stream:
#     if isinstance(chunk.content, str):
#         print(chunk.content, end="", flush=True)
#     else:
#         for item in chunk.content:
#             if item.get("type") == "text":
#                 print(item["text"], end="", flush=True)

# end="" → Prevents adding a newline after each chunk.
# flush=True → Displays the output immediately instead of waiting for the buffer.
