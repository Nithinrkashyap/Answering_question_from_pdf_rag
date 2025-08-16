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
from db.DB_services import (GET_CONNECTION,Insert_Table, get_chat_messages_from_db,get_Tables_DB, GET_CHAT_MESSAGES_FROM_TABLE)



# st.title("Hey Hi i am a rag application")
# st.write("Content of RAG APPLICATION")
from flask import Flask,render_template,jsonify,request, send_from_directory, url_for, redirect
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



@app.route('/')
def home():
    return render_template("home.html")

@app.route('/answer-question')
def answer_question():
    return render_template("Answer_question.html")


@app.route('/submit',methods=['GET','POST'])
def submit():
    print("SUBMITTED")
    
    import asyncio
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
    # /submit?table={TABLE_NAME}&PATH={file_path}&API={API}&QUESTION={User_question}
 
    print("path",request.form.get('PATH') )
    pdf_path = request.form.get('PATH') or request.args.get('PATH')
    User_question = request.form.get('QUESTION') or request.args.get('QUESTION')
    if request.files.get('files_meta_data') is not None:
        File_name= request.files.get('files_meta_data').filename.split('.')[0]
    else:
        File_name= request.args.get('table')
    print('File name is:',File_name)
 
    API =request.form.get('API') or request.args.get('API')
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
    search_result_chunks_text = ""

    for doc in search_result:
        search_result_chunks_text=search_result_chunks_text+doc.page_content
        search_result_chunks_text=search_result_chunks_text+"\n\n"
    
    global chat_History_messages
    system_prompt =f"""
        Your are an helpful AI assistant when the user asks the question
        and you will answer the questions properly based on the given pdf
        If the answer for the question is not available in the system prompt
        Go and search the answers in the previous Question and answers
        Context:
        {search_result_chunks_text}
        Previous Question and answers and System prompt:
        {chat_History_messages}
        """
    
    client = OpenAI(
    api_key=API,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    )
    

    

    chat_History_messages.append({
        "role":"system",
        "content":system_prompt
    })
    
    chat_History_messages.append({
        "role":"user",
        "content":User_question
    })
    
    
    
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
    print("Length of chat_History_messages: before db call",len(chat_History_messages))

    # connect to Mysql db

    try:
        MYSQL_CONNECTOR = GET_CONNECTION()
        
        MYSQL_CURSOR = MYSQL_CONNECTOR.cursor()
        
        query = f"""
        CREATE TABLE IF NOT EXISTS `{File_name}`(
         FILE_ID VARCHAR(36) PRIMARY KEY,
         CREATED_AT TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
         QUESTION TEXT,
         ANSWER TEXT,
         SYSTEM_PROMPT TEXT
        )
        """
        MYSQL_CURSOR.execute(query)
        print("Inserting into table")
        Insert_Table(MYSQL_CONNECTOR,File_name,User_question,AI_RESPONSE,system_prompt)
        chat_History_messages = get_chat_messages_from_db(chat_History_messages)

        # chat_History_messages.append({
        # "role":"system",
        # "content":system_prompt
        # })
    
        # chat_History_messages.append({
        # "role":"user",
        # "content":User_question
        # })

        # chat_History_messages.append(
        # {
        #     "role":"assistant",
        #     "content":AI_RESPONSE
        # }
        # )
        print("Length of chat_History_messages: after db call",len(chat_History_messages))
        TABLES = get_Tables_DB()
        

    except mysql.connector.Error as error:
        print("Failed to connect to MySQL:", error)
    
    finally:
        MYSQL_CONNECTOR.close()
        
    accept =(request.headers.get('Accept') or 'application/json')
    wants_json = ('application/json' in accept) and ('text/html' not in accept)
    print("Accept: ",accept)
    print("wants_json: ",wants_json)
    print("request.is_json: ",request.is_json)
    print("request.args.get('format'): ",request.args.get('format'))


    if request.is_json or wants_json or request.args.get('format') == 'json':

        return jsonify({"ANSWER": AI_RESPONSE,"messages":chat_History_messages, "TABLES": TABLES})
    
    else:

        return redirect(url_for('chat_history', table=File_name, PATH=pdf_path, API=API, QUESTION=User_question))



@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory("uploads", filename)

@app.route('/chat-history')
def chat_history():
    print("Chat-history route \n")
    TABLE_NAME = request.args.get('table')
    print("Table name is: ", TABLE_NAME)
    # file_path = request.args.get('PATH')
    file_path = "uploads/"+TABLE_NAME+".pdf"
    # print("File path is: ", file_path)

    API =request.args.get('API')
    print("API is: ", API)
    User_question = request.args.get('QUESTION')
    print("User question is: ", User_question)
    file_url = None
    if file_path:
        # Use only the filename and serve via uploads route
        filename = os.path.basename(file_path)
        print("File name is ",filename)
        file_url = url_for('uploaded_file', filename=filename)
        print("File url is :", file_url)

    print("Chat-history route \n")
    print("Table name is :", TABLE_NAME)
    if not TABLE_NAME:
        return "Table name is required", 400
   

    CHAT_MESSAGES = GET_CHAT_MESSAGES_FROM_TABLE([], TABLE_NAME)
    
    html_content = f"""
    <html>
    <head>
        <title>Chat History - {TABLE_NAME}</title>
        <style>
            :root {{
                --user-color: #e3f2fd;
                --user-accent: #2196F3;
                --assistant-color: #e8f5e9;
                --assistant-accent: #4CAF50;
            }}
            * {{
                box-sizing: border-box;
                margin: 0;
                padding: 0;
            }}
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                line-height: 1.6;
                color: #333;
                background-color: #f8f9fa;
                padding: 20px;
                max-width: 800px;
                margin: 0 auto;
            }}
            header {{
                text-align: center;
                padding: 20px 0;
                margin-bottom: 30px;
                border-bottom: 1px solid #eaeaea;
            }}
            h1 {{
                font-size: 2rem;
                color: #2c3e50;
                margin-bottom: 10px;
            }}
            .history-container {{
                display: flex;
                flex-direction: column;
                gap: 25px;
            }}
            .message {{
                padding: 15px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.05);
                transition: transform 0.2s ease, box-shadow 0.2s ease;
            }}
            .message:hover {{
                transform: translateY(-2px);
                box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            }}
            .user {{
                background-color: var(--user-color);
                border-left: 4px solid var(--user-accent);
                align-self: flex-start;
            }}
            .assistant {{
                background-color: var(--assistant-color);
                border-left: 4px solid var(--assistant-accent);
                align-self: flex-end;
            }}
            .message strong {{
                display: block;
                margin-bottom: 8px;
                font-size: 0.9rem;
                text-transform: uppercase;
                letter-spacing: 0.5px;
                color: #555;
            }}
            .message-content {{
                font-size: 1.1rem;
                line-height: 1.5;
            }}

            .no-history {{
                text-align: center;
                color: #7f8c8d;
                font-style: italic;
                padding: 40px 20px;
            }}
            .ask-form {{
                background: white;
                padding: 20px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.05);
                margin-bottom: 30px;
            }}
            .ask-form h3 {{
                margin-bottom: 15px;
                color: #2c3e50;
            }}
            .input-row {{
                display: flex;
                gap: 10px;
                align-items: center;
            }}
            .input-row input[type="text"] {{
                flex: 1;
                padding: 12px;
                border: 1px solid #ddd;
                border-radius: 6px;
                font-size: 1rem;
            }}
            .input-row input[type="password"] {{
                width: 150px;
                padding: 12px;
                border: 1px solid #ddd;
                border-radius: 6px;
                font-size: 1rem;
            }}
            .input-row button {{
                padding: 12px 20px;
                background-color: var(--user-accent);
                color: white;
                border: none;
                border-radius: 6px;
                cursor: pointer;
                font-size: 1rem;
                transition: background-color 0.2s ease;
            }}
            .input-row button:hover {{
                background-color: #1976D2;
            }}
            .pdf-viewer {{ 
                max-width: 980px; 
                margin: 16px auto; background:#fff;
                border-radius: 10px; 
                box-shadow: 0 2px 12px rgba(0,0,0,0.08);
                padding: 16px; }}
            .pdf-viewer h3 {{ 
                margin: 0 0 12px 0; 
                color:#1E88E5; 
                }}

        </style>
    </head>
    <body>
        <header>
            <h1>Chat History for {TABLE_NAME}</h1>
        </header>
     """
  
    
    if file_url:
        html_content += f"""
        <div class="pdf-viewer">
            <h3>Source PDF</h3>
            <iframe src="{file_url}" width="100%" height="600" style="border:1px solid #e0e0e0; border-radius:8px;"></iframe>
        </div>
        """
    
    html_content += """
      <div class="history-container">
    """


    for msg in CHAT_MESSAGES:
        question = msg['QUESTION']
        answer = msg['ANSWER']
        html_content += f"""
            <div class="message user">
                <strong>Question:</strong>
                <div class="message-content">{question}</div>
            </div>
            <div class="message assistant">
                <strong>Answer:</strong>
                <div class="message-content">{answer}</div>
            </div>
        """
    html_content += f"""
        </div>
        
        <form class="ask-form" method="POST" action="/submit?table={TABLE_NAME}&PATH={file_path}&API={API}&QUESTION={User_question}">
            <h3>Ask a Follow-up Question</h3>
            <input type="hidden" name="TABLE_NAME" value="{TABLE_NAME}" />
            <div class="input-row">
                <input type="text" name="QUESTION" placeholder="Type your question here..." required />
                <button type="submit">Submit</button>
            </div>
        </form>
        
    </body>
    </html>
    """


    return html_content, 200, {'Content-Type': 'text/html'}

    

if  __name__ =="__main__":
    print("Length of chat_History_messages:  outside routes",len(chat_History_messages))
    Run_streamlit_apps()
    app.run(host="127.0.0.1", port=3000, debug=True, use_reloader=True)
