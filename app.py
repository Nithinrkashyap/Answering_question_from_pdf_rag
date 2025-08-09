# import streamlit as st
import subprocess as sp
from langchain_community.document_loaders import PyPDFLoader
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import os
from openai import OpenAI
from langchain_qdrant import QdrantVectorStore
from dotenv import load_dotenv
import mysql.connector
import uuid


load_dotenv(dotenv_path="conf/.env")
# st.title("Hey Hi i am a rag application")
# st.write("Content of RAG APPLICATION")
from flask import Flask,render_template,jsonify,request
app = Flask(__name__, template_folder="frontend")

chat_History_messages=[]

def Run_streamlit_apps():
    streamlit_apps_list ={
        home:"./streamlit_apps/home.py",
        "Answerquestion":"./streamlit_apps/Answer-question.py"
    }
    
    Ports ={
        home:"8501", 
        "Answerquestion":"8502"
        
    }
    for port,stm_app in streamlit_apps_list.items():
        print("Path: ",stm_app)
        sp.Popen(
            ["streamlit","run",stm_app,"--server.port",Ports[port] ]
        )

def Insert_Table(MYSQL_CURSOR,MYSQL_CONNECTOR,File_name,User_question,AI_RESPONSE,system_prompt):
    try:
        query =f"""
        INSERT INTO `{File_name}`
        (FILE_ID, QUESTION, ANSWER, SYSTEM_PROMPT)
        VALUES 
        (%s,%s,%s,%s)
        """
        FILE_ID =str(uuid.uuid4())
        val =(FILE_ID, User_question, AI_RESPONSE, system_prompt)
        MYSQL_CURSOR.execute(query, val)
        MYSQL_CONNECTOR.commit()

    except mysql.connector.Error as error:
        print("Failed while inserting record into TABLE",error)

    finally:
        MYSQL_CURSOR.close()




@app.route('/')
def home():
    return render_template("home.html")

@app.route('/answer-question')
def answer_question():
    return render_template("Answer_question.html")


@app.route('/submit',methods=['POST'])
def submit():
    print("SUBMITTED")
    
    import asyncio
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
    
    print("path",request.form.get('PATH') )
    pdf_path = request.form.get('PATH')
    User_question = request.form.get('QUESTION')
    File_name = request.files.get('files_meta_data').filename
    print('File name is:',File_name)
    API =request.form.get('API')
    loader = PyPDFLoader(
    file_path= pdf_path
    # file_path="./nodejs.pdf"
    )
    docs = loader.load()
    textSplitter = RecursiveCharacterTextSplitter(chunk_size =1000, 
                                              chunk_overlap = 200)

    split_docs = textSplitter.split_documents(documents=docs)
    
    embedder = GoogleGenerativeAIEmbeddings(
    model="models/text-embedding-004",
    google_api_key=API
    )
    vector_store =QdrantVectorStore.from_documents(
    documents=[],
    collection_name=File_name,
    embedding= embedder,
    url="http://localhost:6333"
    )
    vector_store.add_documents(split_docs)

    retriver = QdrantVectorStore.from_existing_collection(
    collection_name=File_name,
    embedding=embedder,
    url="http://localhost:6333"
    )

    search_result =retriver.similarity_search(
     query=User_question, 
    )
    search_result_chunks_text=""

    for doc in search_result:
        search_result_chunks_text=search_result_chunks_text+doc.page_content
        search_result_chunks_text=search_result_chunks_text+"\n\n"
    
    system_prompt =f"""
        Your are an helpful AI assistant when the user asks the question
        and you will answer the questions properly based on the given pdf
        Context:
        {search_result_chunks_text}
        """
    
    client = OpenAI(
    api_key=API,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    )
    
    global chat_History_messages
    
    if not chat_History_messages:
        chat_History_messages.append({
            "role":"system",
            "content":system_prompt
        })
    
    chat_History_messages.append(
        {
            "role":"user",
            "content":User_question
        }
    )
    
    
    
    result=client.chat.completions.create(
    model="gemini-2.0-flash",
    messages=chat_History_messages
    )


    
    AI_RESPONSE = result.choices[0].message.content
    chat_History_messages.append(
        {
            "role":"assistant",
            "content":AI_RESPONSE
        }
    )

    # connect to Mysql db

    try:
        MYSQL_CONNECTOR =  mysql.connector.connect(
            host = os.getenv('MYSQL_HOST'),
            user =os.getenv('MYSQL_USER'),
            password =os.getenv('MYSQL_PASSWORD'),
            database = os.getenv('MYSQL_DATABASE')
         )
        
        MYSQL_CURSOR = MYSQL_CONNECTOR.cursor()
        
        query = f"""
        CREATE TABLE IF NOT EXISTS `{File_name}`(
         FILE_ID VARCHAR(36) PRIMARY KEY,
         QUESTION TEXT,
         ANSWER TEXT,
         SYSTEM_PROMPT TEXT
        )
        """
        MYSQL_CURSOR.execute(query)
        Insert_Table(MYSQL_CURSOR,MYSQL_CONNECTOR,File_name,User_question,AI_RESPONSE,system_prompt)

    
    except mysql.connector.Error as error:
        print("Failed to connect to MySQL:", error)
    
    finally:
        MYSQL_CONNECTOR.close()


    # print("The result is :",result.choices[0].message.content)
    return jsonify({"ANSWER": AI_RESPONSE})
    

if  __name__ =="__main__":
    Run_streamlit_apps()
    app.run(port=3000)
