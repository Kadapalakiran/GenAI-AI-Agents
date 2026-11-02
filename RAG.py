# from fastapi import FastAPI
# from google import genai

# app = FastAPI()

# client = genai.Client(
#     api_key="AIzaSyCxaPxXw3DHMd-Ou1ARccA_jreaHUtHVss"
# )

# @app.get("/")
# def home():

#     models = client.models.list()

#     return {
#         "models": [m.name for m in models]
#     }
# ==========================================
# Import Required Libraries
# ==========================================

# FastAPI is used to create APIs , To get Upload File Meta Data, To make Upload File as Mandatory
from fastapi import FastAPI , UploadFile, File

# New Gemini SDK
from google import genai

# ChromaDB Vector Database
import chromadb

# Used to generate unique IDs
import uuid

#pdf reader & Document Reader
from pypdf import PdfReader
from docx import Document

#this is used to get the content 
from pydantic import BaseModel

#
import json

import pymysql as DB




# ==========================================
# Create FastAPI Application
# ==========================================

app = FastAPI()


# ==========================================
# Configure Gemini Client
# ==========================================

# Replace with your Gemini API Key
client = genai.Client(
    #api_key="AIzaSyCxaPxXw3DHMd-Ou1ARccA_jreaHUtHVss"
    api_key="AIzaSyCI_1UefGWxa1MP-yPqCbqsevQFyR5RTSc"
)
Emb_client = genai.Client(
    api_key="AIzaSyCxaPxXw3DHMd-Ou1ARccA_jreaHUtHVss"
    #api_key="AIzaSyCI_1UefGWxa1MP-yPqCbqsevQFyR5RTSc"
)


# ==========================================
# Create / Open ChromaDB Database
# ==========================================

# Creates a folder called chroma_DB
# If it already exists, ChromaDB will reuse it
chroma_client = chromadb.PersistentClient(
    path="./chroma_DB"
)


# ==========================================
# Create Collection
# ==========================================

# Collection is similar to a table in SQL
courses_collection  = chroma_client.get_or_create_collection(
     name="Course"
)

MyAcademycollection = chroma_client.get_or_create_collection(
     name="MyAcademy"
)



# ==========================================
# Home API
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Server Running Successfully"
    }


# ==========================================
# Insert Data into ChromaDB
# ==========================================

@app.get("/add-data")
def add_data():

    # Sample course data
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

        # Generate embedding vector using Gemini
        embedding_response = client.models.embed_content(
            model="gemini-embedding-001",
            contents=chunk
        )

        # Extract vector values
        embedding = embedding_response.embeddings[0].values

        # Generate unique document ID
        doc_id = str(uuid.uuid4())

        # Store data in ChromaDB
        courses_collection.add(
            ids=[doc_id],
            documents=[chunk],
            embeddings=[embedding]
        )

        # Save response data
        response.append({
            "id": doc_id,
            "text": chunk,
            "embeddings":embedding
        })

    return {
        "message": "Data Added Successfully",
        "data": response

    }


def pdf(file):
    print("pdf meta code")
    pdf_Reader = PdfReader(file.file)
    data=""
    for page in pdf_Reader.pages:
        data = data + page.extract_text()

    return data

def doct(file):
     print("document meta code")
     doc_reader = Document(file.file)
     data=""
     for para in doc_reader.paragraphs:
          data = data + para.text
     return data

def text(file):
     print("text meta code")
     data = file.file.read().decode("utf-8", errors="ignore")
     print(type(data))

     return data

def convert_to_Chunks(data):
     
     chunk_Size = 250
     chunks=[]
     for index in range(0,len(data),chunk_Size):
          chunks.append(data[index:index+chunk_Size])
     return chunks

@app.post("/test")
def test():
     data = "abcdefghijklmnopqrstuvwxyz"
     chunk_data = convert_to_Chunks(data)
     return{"message":chunk_data}

@app.post("/UploadFile")
def UploadFile(file : UploadFile = File(...)):
    file_name = file.filename
    print(file_name)
    process_msg = ""
    data = ""
    if file_name.endswith(".pdf"):
        process_msg = "pdf"
        data = pdf(file)
        
    elif file_name.endswith(".docx") or file_name.endswith(".doc"):
            process_msg = "document"
            data = doct(file)
            
    elif file_name.endswith(".txt"):
            process_msg = "text"
            data = text(file)
    else:
         return{"File not supporting"}
    
    chunk_data = convert_to_Chunks(data)
    
    response = []
    for chunk in chunk_data:
         embedding_response = client.models.embed_content(
              model="gemini-embedding-001",
              contents=chunk
         )
         embedding = embedding_response.embeddings[0].values
         id = str(uuid.uuid4())

         MyAcademycollection.add(
              ids=[id],
              documents=[chunk],
              embeddings=[embedding]
         )
         response.append({
              "id":id,
              "text":chunk,
              "embedding":embedding
         })
         
            
    # print(response)
    return {"message": "File to Upload" , "Filename":file.filename , "fileType":process_msg}


class chartrequest(BaseModel):
         userID:int
         message:str
def DBconnect():
     connection = DB.connect(host='localhost',user='root',password='252003',port=3306,database='genai',cursorclass=DB.cursors.DictCursor)
     return connection

@app.post("/chart")
def chart(chart_Req : chartrequest):
     #print(chart_Req.Ask)
     Embedding_chart_Req = Emb_client.models.embed_content(
          model="gemini-embedding-001",
          contents=chart_Req.message
     )
     conn = DBconnect()
     get_query = "select MessageText, MessageType from ChatMessages where UserID = %s ORDER BY MessageID DESC"
     cursor = conn.cursor()
     cursor.execute(get_query,(chart_Req.userID))
     HistoryChart = cursor.fetchall()
     conn.close()

     history_text = "\n".join(
          f"{x['MessageType']}: {x['MessageText']}"
          for x in HistoryChart
          )


     #print(Embedding_chart_Req.embeddings[0].values)

     VectorDBResult = MyAcademycollection.query(query_embeddings=[Embedding_chart_Req.embeddings[0].values],n_results=3)
     context = "\n\n--------------------\n\n".join(VectorDBResult["documents"][0])
     prompt = f"""
You are the official Course Assistant for Kiran Academy.
Use only the information available in the course documentation.
COURSE DOCUMENTATION:
{context}
USER QUESTION:
{chart_Req.message}
PREVIOUS CharHistory:
{ history_text }
RULES:
1. Answer only from the course documentation.
2. Do not make assumptions.
3. Do not invent course topics, pricing, benefits, contact details, or course content.
4. If the answer is not available in the documentation, reply exactly:
"This information is not available in the course documentation."
5. Be professional, friendly, and helpful.
6. Explain concepts in simple language.
7. Recommend relevant courses only when the user asks for guidance, suggestions, career advice, or course recommendations.
8. If the user sends only a greeting such as:
   - hi
   - hello
   - hey
   - good morning
   - good afternoon
   - good evening

   Respond with:

   "Hello! Welcome to Kiran Academy.

   We offer:
   - Generative AI Course
   - Agentic AI Course
   - Power BI Course

   How can I help you today?"

   Do not provide course syllabus, pricing, benefits, or contact information unless the user specifically asks.
9. Only provide detailed information when the user asks about:
   - Course topics
   - Pricing
   - Duration
   - Benefits
   - Projects
   - Contact details
   - Enrollment
   - Learning path
10. If information is available in the documentation, provide complete details.
11. If the user asks for course recommendations, suggest the most relevant course based on their requirement.
12. Keep answers concise unless the user requests detailed information.
13. Answer only the information requested by the user.
If the user asks about pricing:
- Provide pricing details only.
- Provide payment methods if available.
- Do not provide syllabus, course recommendations, benefits, or learning paths unless explicitly requested.
If the user asks about a specific course:
- Provide only information related to that course.
If the user asks about benefits:
- Provide only benefits.
Keep responses focused on the user's question.
RESPONSE FORMAT:
## Answer
## Course Details (if applicable)
## Benefits (if applicable)
## Recommended Course (if applicable)
## Contact Information (only if specifically requested)
"""
     try:
        GeminiResponse = client.models.generate_content(model="gemini-3.6-flash",contents=prompt)
        result = GeminiResponse.text
        conn = DBconnect()
        #user & Bot input insert
        InserQuery = '''INSERT INTO ChatMessages (UserID, MessageText, MessageType)
        VALUES (%s, %s, %s)'''
        DataToInsert =[
             (chart_Req.userID,chart_Req.message,"User"),
             (chart_Req.userID,result,"Bot")
             ]
        cursor = conn.cursor()
        cursor.executemany(InserQuery,DataToInsert)
        conn.commit()
        conn.close()

     
        return{
            "Question":chart_Req.message,
            "Answer":result,
            "Chunks": VectorDBResult["documents"][0],
            "chartHistory":HistoryChart,
            "prompt":prompt
            }
     except Exception as e:
        return {
            "Question": chart_Req.message,
            "Status": "Failed",
            "Error": str(e),
             "Chunks": VectorDBResult["documents"][0],
             "chartHistory":HistoryChart,
             "prompt":prompt
            }

class GetInput(BaseModel):
         userID:int
         message:str



@app.post("/DB")
def DataBase(input : GetInput):
     conn = DBconnect()
     #conn = DB.connect(host='localhost',user='root',password='252003',port=3306,database='genai',cursorclass=DB.cursors.DictCursor)
     get_query = "select * from ChatMessages where UserID = %s"
     cursor = conn.cursor()
     cursor.execute(get_query,(input.userID))
     Data = cursor.fetchall()
     conn.close()
     return{
          "userID":input.userID,
          "message":input.message,
          "DBResult":Data
          }



