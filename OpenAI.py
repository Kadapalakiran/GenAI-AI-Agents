from fastapi import FastAPI
from openai import OpenAI
import chromadb
import uuid

# FastAPI App
app = FastAPI()

# OpenAI Client
client = OpenAI(
    api_key="OPENAI_API_KEY"
)

# ChromaDB
chroma_client = chromadb.PersistentClient(
    path="./chroma_DB"
)

collection = chroma_client.get_or_create_collection(
    name="course"
)

@app.get("/add-data")
def add_data():

    data = [
        "ReactJS Course",
        "AWS Deployment",
        "Payment Gateway Integration"
    ]

    for text in data:

        response = client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )

        embedding = response.data[0].embedding

        collection.add(
            ids=[str(uuid.uuid4())],
            documents=[text],
            embeddings=[embedding]
        )

    return {"message": "Success"}

@app.get("/search")
def search(query: str):

    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=query
    )

    query_embedding = response.data[0].embedding

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=3
    )

    return results

@app.get("/ask")
def ask(question: str):

    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=question
    )

    results = collection.query(
        query_embeddings=[response.data[0].embedding],
        n_results=3
    )

    context = "\n".join(results["documents"][0])

    answer = client.chat.completions.create(
        model="gpt-5",
        messages=[
            {
                "role": "system",
                "content": "Answer using the context."
            },
            {
                "role": "user",
                "content": f"""
Context:
{context}

Question:
{question}
"""
            }
        ]
    )

    return {
        "answer": answer.choices[0].message.content
    }