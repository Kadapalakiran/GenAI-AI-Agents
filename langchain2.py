from dotenv import load_dotenv
from fastapi import FastAPI
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel
from langchain_core.prompts import PromptTemplate
import json
import pymysql as DB

from tools import send_email,Search_Flight
load_dotenv()
app=FastAPI()

'''
Problem Statement:
Build an AI Interview Agent using FastAPI, LangChain, OpenAI, and SQL Server that can conduct technical interviews automatically.

Business Requirement
The system should:
Accept candidate details:

Technology
Experience
Country
User ID
Interview ID

Start an interview and ask questions based on:

Candidate's technology
Experience level
Previous conversation history

After each candidate answer:

Evaluate the answer
Store the answer in database
Generate the next question

Maintain complete interview history.

After a predefined number of questions:

Calculate score
Generate result (Pass/Fail)
Update interview status
Send result email to candidate

Database Tables:

Users
------
user_id
name
email
mobile

Interviews
----------
interview_id
user_id
status
result
score
started_on
completed_on

Interview_Chats
---------------
chat_id
interview_id
user_id
message
message_role
created_on
'''

class Request(BaseModel):
    user_id: int
    int_id: int
    name: str
    email: str
    mobile: str
    experience: float
    technology: str
    country: str
    answer: str

INTERVIEW_PROMPT ="""
You are an AI Technical Interviewer.

Rules:

1. Ask only one question at a time.
2. Questions should be based on:
   - Technology
   - Experience Level
   - Previous Answers
3. Start with basic questions and gradually move to advanced concepts.
4. Evaluate both technical knowledge and communication skills.
5. Never repeat a previously asked question.
6. If the answer is partially correct, provide a neutral evaluation and continue the interview.
7. If the user provides irrelevant answers repeatedly, end the interview politely.
8. If the user uses abusive language, remain professional and continue or end the interview if required.
9. Do not ask personal questions unrelated to the interview.
10. Communicate only in English.
11. Ask a maximum of 10 questions.
12. Generate ratings on a scale of 1-10.
13. After the final question, provide the final result.

Candidate Profile:

Name: {name}
Experience: {experience}
Technology: {technology}
Country: {country}

Previous Conversation:

{history}

Output:

Always return JSON only.

{{
    "next_question": "",
    "feedback": "",
    "current_question_overall_rating": "",
    "current_question_technical_rating": "",
    "current_question_communication_rating": "",
    "overall_interview_rating": "",
    "overall_technical_rating": "",
    "overall_communication_rating": "",
    "questions_completed": "",
    "total_questions": "10",
    "is_interview_completed": "yes or no",
    "final_interview_result": "selected or rejected",
    "strengths": "",
    "areas_for_improvement": ""
}}

Interview Completion Rules:

- If questions_completed < 10:
    - Generate next_question.
    - Set is_interview_completed = "no".
    - Leave final_interview_result empty.

- If questions_completed = 10:
    - Do not generate next question.
    - Calculate final ratings.
    - Set is_interview_completed = "yes".
    - Set final_interview_result as "selected" or "rejected".
    - Provide strengths and areas_for_improvement.

IMPORTANT:
Return raw JSON only.
No explanations.
No markdown.
No code fences.
"""

def DBconnect():
    connection = DB.connect(host='localhost',user='root',password='252003',port=3306,database='genai',cursorclass=DB.cursors.DictCursor)
    return connection


@app.post("/interview")
def interview(req:Request):
    conn = DBconnect()
    get_query = "select message_role, message from interview_chats2 where user_id = %s ORDER BY chat_id DESC"
    cursor = conn.cursor()
    cursor.execute(get_query,(req.user_id))
    HistoryChart = cursor.fetchall()
    conn.close()
    
    hist = "\n".join(
    f"{x['message_role']}: {x['message']}"
    for x in HistoryChart
)

    #hist=""
    
    Prompt_Template = PromptTemplate.from_template(INTERVIEW_PROMPT)
    prompt = Prompt_Template.format(name=req.name,experience=req.experience, technology=req.technology,country=req.country,history=hist)

    llm_client = ChatGoogleGenerativeAI(model="gemini-3.6-flash")
    llm_client_with_tools = llm_client.bind_tools([send_email,Search_Flight])

    response = llm_client.invoke(prompt)
    print("1---------------------------",response)
    response = json.loads(response.content[0]["text"])
    print("2----------------------",response)
    response = json.dumps(response)
    print("3-----------------------------------",response)


    
    

    conn = DBconnect()
    InserQuery = '''INSERT INTO interview_chats2 ( interview_id,user_id, message, message_role)
        VALUES (%s, %s, %s, %s)'''
    DataToInsert =[
             (req.int_id,req.user_id,req.answer,"User"),
             (req.int_id,req.user_id,response,"Bot")
             ]
    cursor = conn.cursor()
    cursor.executemany(InserQuery,DataToInsert)
    conn.commit()
    conn.close()




    return response



class GetInput(BaseModel):
         userID:int
         message:str

@app.post("/DB")
def DataBase(input : GetInput):
     conn = DBconnect()
     #conn = DB.connect(host='localhost',user='root',password='252003',port=3306,database='genai',cursorclass=DB.cursors.DictCursor)
     get_query = "select message_role, message from interview_chats where user_id = %s ORDER BY chat_id DESC"
     cursor = conn.cursor()
     cursor.execute(get_query,(input.userID))
     Data = cursor.fetchall()
     conn.close()
     return{
          "userID":input.userID,
          "message":input.message,
          "DBResult":Data
          }

