from fastapi import FastAPI

from llama_index.core import VectorStoreIndex
from llama_index.core import SimpleDirectoryReader
from llama_index.llms. import Gemini
from dotenv import load_dotenv
import os


load_dotenv()
app = FastAPI()

APIKey= os.getenv("api_key")
print(APIKey)


@app.post("/llama-chart")
def llama_chart():
    return{"API is working"}

