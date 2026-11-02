# FastAPI is used to create APIs
from fastapi import FastAPI

# BaseModel validates incoming JSON data
from pydantic import BaseModel

# OpenAI library is used to communicate with ChatGPT
from openai import OpenAI

# Create FastAPI application object
app = FastAPI()

# Connect to OpenAI using your API key
# Without this, OpenAI won't know who is making the request
APIKey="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"
client = OpenAI(api_key=APIKey)
#sk-proj-id39ix1bRTF198ZHPeITlej05-wXd8q3OJ5cpXH6gYOZ0eQHOLQmWE8f0_24ckWBtAl0tg5y3aT3B1bkFJ1MWiz-LM9jXnv6zGP9z6EsxEsxnImeI0S8-P0vS65EeDFwopUmAV8Ikz_iz-Fq2BHjED9uU9gA
# Define the structure of the request body
# User must send a field called 'message'
class RequestData(BaseModel):
    message: str

# Create a POST API endpoint
# URL: /chat
@app.post("/openai/chat")
def chat(request: RequestData):

    # Send the user's message to GPT
    response = client.responses.create(
        model="gpt-5-mini",          # Which AI model to use
        input=request.message   # User's question/prompt
    )

    # Return GPT's answer to the user
    return {
        "message": response.output_text
    }