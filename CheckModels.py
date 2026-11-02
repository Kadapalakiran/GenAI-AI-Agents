from fastapi import FastAPI
from google import genai
from openai import OpenAI

app = FastAPI()

# Gemini Client
gemini_client = genai.Client(
    api_key="AIzaSyCxaPxXw3DHMd-Ou1ARccA_jreaHUtHVss"
)

# OpenAI Client
openai_client = OpenAI(
    api_key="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"
)


@app.get("/")
def home():

    try:
        gemini_models = gemini_client.models.list()

        openai_models = openai_client.models.list()

        return {
            "GeminiModels": [
                model.name
                for model in gemini_models
            ],

            "OpenAIModels": [
                model.id
                for model in openai_models.data
            ]
        }

    except Exception as e:
        return {
            "error": str(e)
        }