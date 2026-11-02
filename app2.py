# Import required libraries
# FastAPI is used to create APIs
from fastapi import FastAPI
# BaseModel validates incoming JSON data
from pydantic import BaseModel
# Gemini library is used to communicate with Google AI
import google.generativeai as genai

import json

# Create FastAPI application object
app = FastAPI()

# Connect to Gemini using your API key
# Without this, Gemini won't allow requests
genai.configure(api_key="AIzaSyCxaPxXw3DHMd-Ou1ARccA_jreaHUtHVss")

# Load the Gemini AI model
# This is the model that will generate responses
model = genai.GenerativeModel("gemini-3.6-flash")

# Define the structure of the request body
class RequestData(BaseModel):
    message: str

# Create a POST API endpoint
# URL: /chat
@app.post("/chart")
def chart(request: RequestData):
    prompt = f'''
    Convert the following points into a professional Daily Status Update.
    
    Guidelines:
    - Use clear and professional language.
    - Correct grammar and spelling mistakes.
    - Keep each point concise and easy to understand.
    - Maintain the original meaning.
    - Use proper project names and capitalize terms such as Development (Dev), Production (Prod), Testing, Protocol, and Approval.
    - Do not add extra information.
    - Return the output ONLY in valid JSON format.
    - Do not include markdown, explanations, or code blocks.
    
    Expected JSON format:
    {{
        "title": "Daily Status Update",
        "points": [
            "Point 1",
            "Point 2",
            "Point 3",
            "Point 4",
            "Point 5"
        ]
    }}
    Points:
    {request.message}
    '''
  
    try:
        # Send the user's message to Gemini
        response = model.generate_content(prompt)
        # Return Gemini's answer to the user
        result=json.loads(response.text)
        print(result)
        return result
    except Exception as e:
        return {"error": str(e)}