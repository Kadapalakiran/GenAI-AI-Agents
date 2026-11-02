# ==========================================
# Import Required Libraries
# ==========================================

# FastAPI is used to create APIs
from fastapi import FastAPI

# OpenAI SDK
from openai import OpenAI

# ChromaDB Vector Database
import chromadb

# Used to generate unique IDs
import uuid


# ==========================================
# Create FastAPI Application
# ==========================================

app = FastAPI()


# ==========================================
# Configure OpenAI Client
# ==========================================

client = OpenAI(
    api_key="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"
)


# ==========================================
# Create / Open ChromaDB Database
# ==========================================

chroma_client = chromadb.PersistentClient(
    path="./chroma_DB"
)


# ==========================================
# Create Collection
# ==========================================

courses_collection = chroma_client.get_or_create_collection(
    name="course"
)


# ==========================================
# Home API
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Server Running Successfully OpenAI"
    }


# ==========================================
# Insert Data into ChromaDB
# ==========================================

@app.get("/add-dataOpenAI")
def add_data():

    # Sample Course Data
    data = [
        "AI Powered",
        "ReactJS Course",
        "Price 8000",
        "MRP 10000",
        "4 Year Video Access",
        "Amazon UI Clone Project",
        "Payment Integration",
        "Payment Gateway Integration",
        "AWS Deployment"
    ]

    response = []

    # Loop through each text
    for chunk in data:

        # Generate Embedding Vector Using OpenAI
        embedding_response = client.embeddings.create(
            model="text-embedding-3-small",
            input=chunk
        )

        # Extract Vector
        embedding = embedding_response.data[0].embedding

        # Generate Unique ID
        doc_id = str(uuid.uuid4())

        # Store Data in ChromaDB
        courses_collection.add(
            ids=[doc_id],
            documents=[chunk],
            embeddings=[embedding]
        )

        # Store Response
        response.append({
            "id": doc_id,
            "text": chunk,
            "embedding": embedding
        })

    return {
        "message": "Data Added Successfully",
        "data": response
    }


# ==========================================
# Search Similar Data
# ==========================================

@app.get("/search")
def search(query: str):

    # Convert Query into Embedding
    query_response = client.embeddings.create(
        model="text-embedding-3-small",
        input=query
    )

    query_embedding = query_response.data[0].embedding

    # Search Inside ChromaDB
    results = courses_collection.query(
        query_embeddings=[query_embedding],
        n_results=3
    )

    return {
        "search_query": query,
        "results": results
    }