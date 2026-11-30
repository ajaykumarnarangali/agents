# --- structured output ---
# Structured Output means instructing the AI to return its response in a predefined format (such as JSON or a schema),
# so your application can easily read, validate, and process the output.

# types of output in langchain

# JSON: Returns data as key-value pairs.
# Pydantic: Defines an output structure using Python models, with type validation.
# TypedDict: Defines the expected structure and types using Python's TypedDict.
# JSON Schema: Defines the expected JSON structure, fields, and data types.

from dotenv import load_dotenv
import os
from langchain.chat_models import init_chat_model

load_dotenv()

os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")
model = init_chat_model("groq:openai/gpt-oss-20b")

# pydentic--------------
from pydantic import BaseModel, Field


class Movie(BaseModel):
    title: str = Field(description="The title of the movie")
    year: int = Field(description="This year the movie was released")
    director: str = Field(description="The director of the movie")
    rating: float = Field(description="The movies rating out of 10")


class Actor(BaseModel):
    name: str
    role: str


class MovieDetails(BaseModel):
    title: str
    year: int
    cast: list[Actor]
    genres: list[str]
    budget: float | None = Field(None, description="Budget in millions USD")


pydantic_structure = model.with_structured_output(MovieDetails)
# response=pydantic_structure.invoke("give details of the movie avatar first part")
# print(response)

# TypedDict-------------

from typing_extensions import TypedDict, Annotated


class MovieDict(TypedDict):
    """A movie with details."""

    title: Annotated[str, ..., "The title of the movie"]
    year: Annotated[int, ..., "The year the movie was released"]
    director: Annotated[str, ..., "The director of the movie"]
    rating: Annotated[float, ..., "The movie's rating out of 10"]


typedDict_structure = model.with_structured_output(MovieDict)
# response = typedDict_structure.invoke("give details of the movie avatar first part")
# print(response)

# diff between pydantic and typeddict

# - Pydantic (BaseModel): Defines the data structure and performs runtime validation.
# If incompatible data types or invalid values are provided, it raises a ValidationError (though compatible values may be converted).
# - TypedDict: Defines the expected dictionary structure and data types but does not perform runtime validation.
# It mainly helps static type checkers identify type mismatches.


# Data Classes
# In Python, dataclasses are used to create classes mainly for storing structured data,
# without writing repetitive methods like __init__() yourself.

from pydantic import BaseModel, Field
from langchain.agents import create_agent


class ContactInfo(BaseModel):
    """Contact information for a person."""

    name: str = Field(description="The name of the person")
    email: str = Field(description="The email address of the person")
    phone: str = Field(description="The phone number of the person")


agent = create_agent(
    model="google_genai:gemini-3.5-flash-lite",
    response_format=ContactInfo,
    system_prompt="You are a helpful assistant.",
)

# result = agent.invoke({
#     "messages": [
#         {"role": "user", "content": "Find contact information for John"}
#     ]
# })

# print(result["structured_response"])

from dataclasses import dataclass

@dataclass
class ContactInfo:
    """Contact information for a person."""

    name: str
    email: str
    phone: str

# using data class, so that , we can also use this for structured output