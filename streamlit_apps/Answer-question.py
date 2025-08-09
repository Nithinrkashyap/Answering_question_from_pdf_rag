from openai.types import upload
import streamlit as st 
import requests
from pathlib import Path

Enter_key = st.text_input("Enter the API Key",placeholder ="Enter Gemini key....!!!")
st.markdown("""
<div style='padding: 10px; background-color: #e6f2ff; border-radius: 8px; border: 1px solid #3399ff; margin-bottom: 10px;'>
    <span style='color: #003366; font-size: 16px; font-weight: bold;'>
        ℹ️ Please <a href="https://aistudio.google.com/app/apikey" target="_blank">generate your Gemini API key here</a> and paste it above.
    </span>
</div>
""", unsafe_allow_html=True)

uploaded_file =st.file_uploader("Choose a file...",type=["pdf"])
print('uploaded_file',uploaded_file)

if uploaded_file is not None:
    print("Uploaded file gets uploaded successfully")
    st.write("File uploaded successfully .....")

User_question = st.text_input("Enter the question ", placeholder="Type here...")
print('User question',User_question)
st.write(" ")
st.write(" ")
st.write(" ")


def save_uploads(PATH):
    with open(PATH, "wb") as f:
        print("f is: ",f)
        f.write(uploaded_file.getbuffer())



submit_style = """
    <style>
        .chatgpt-submit {
            background-color: #10a37f;
            color: white;
            border: none;
            padding: 0.5em 2em;
            border-radius: 24px;
            font-size: 18px;
            font-weight: 600;
            cursor: pointer;
            transition: background 0.2s;
            margin-top: 10px;
            margin-bottom: 10px;
            box-shadow: 0 2px 8px rgba(16,163,127,0.1);
        }
        .chatgpt-submit:hover {
            background-color: #13c296;
        }
        .center-btn {
            display: flex;
            justify-content: center;
        }
    </style>
"""
st.markdown(submit_style, unsafe_allow_html=True)

submit = st.button("➤ Submit", key="chatgpt_submit", help="Submit your message", use_container_width=True)

if submit:
    if (uploaded_file is not None) and User_question and Enter_key:
        upload_dir = Path('uploads')
        save_path = upload_dir / uploaded_file.name
        print('File name is:',uploaded_file.name)
        print('save path as:', save_path)
        save_uploads(save_path)
        response =requests.post("http://localhost:3000/submit",files={"files_meta_data":(uploaded_file.name,uploaded_file,uploaded_file.type)},data ={'QUESTION':User_question, "PATH":save_path,"API":Enter_key} )
        print("Response is: ",response.json())
        st.write("🤖: ",response.json()["ANSWER"])
        
