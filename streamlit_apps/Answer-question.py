import streamlit as st 
import requests
from pathlib import Path

print("Session state is: ",st.session_state)
if "sidebar_open" not in st.session_state:
    st.session_state.sidebar_open = False

st.sidebar.title("Chats")
sidebar_button = st.sidebar.button("💬", key="hamburger");

if sidebar_button:
    st.session_state.sidebar_open = not st.session_state.sidebar_open


# if st.session_state.sidebar_open:
#     # st.sidebar.title("Chats")
#     st.sidebar.write("Chat history or PDF selection goes here...")
# else:
#     st.sidebar.write("")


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
         .stLinkButton > a {
        display: block;
        text-align: center;
        text-decoration: none !important;
        background: linear-gradient(to bottom, #28a745, #218838);
        color: white !important;
        border-radius: 8px;
        padding: 10px 16px;
        margin: 6px 0;
        font-weight: 500;
        font-size: 0.9rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        position: relative;
        overflow: hidden;
        width: 100%;
    }
    
    .stLinkButton > a:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 8px rgba(0,0,0,0.15);
        background: linear-gradient(to bottom, #218838, #1e7e34);
    }
    
    .stLinkButton > a:active {
        transform: translateY(1px);
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    .stLinkButton > a::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(255,255,255,0.2);
        transform: translateX(-100%);
        transition: transform 0.3s ease;
    }
    
    .stLinkButton > a:hover::after {
        transform: translateX(0);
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
        st.session_state.save_path = str(save_path)
        st.session_state.User_question= User_question
        st.session_state.Enter_key = Enter_key

        save_uploads(save_path)
        with st.spinner("loading....."):
            response =requests.post("http://localhost:3000/submit",
            files={"files_meta_data":(uploaded_file.name,uploaded_file,uploaded_file.type)},
            data ={'QUESTION':User_question, 
            "PATH":save_path,
            "API":Enter_key} ,
            headers={"Accept": "application/json"},
            params={"format":"json"}
            )
        
        print("Response is: ",response.json())
        if "TABLES" in response.json():
            st.session_state.tables = response.json()["TABLES"]
        # print("Response is: ",response.json())
        st.write("🤖: ",response.json()["ANSWER"])
        st.write("🤖: ",response.json()["messages"])

if st.session_state.sidebar_open:
    if "tables" in st.session_state and st.session_state.tables:
        for table in st.session_state.tables:
            # st.sidebar.markdown(f"""
            # <button onclick="window.open('http://localhost:3000/chat-history?table={table}', '_blank')" style="
            #     background-color: #28a745;
            #     color: white;
            #     border: none;
            #     padding: 8px 16px;
            #     border-radius: 5px;
            #     cursor: pointer;
            #     width: 100%;
            #     margin: 2px 0;
            # ">{table}</button>
            # """, unsafe_allow_html=True)
            save_path = getattr(st.session_state, 'save_path', '')
            User_question = getattr(st.session_state, 'User_question', '')
            Enter_key = getattr(st.session_state, 'Enter_key', '')


            st.sidebar.link_button(
                label=table,
                url=f"http://localhost:3000/chat-history?table={table}&API={Enter_key}&PATH={save_path}&QUESTION={User_question}",
                use_container_width=True,
                help=f"Open chat history for {table}",
                icon="📄",
                type="primary"
            )
    else:
        st.sidebar.write("No PDFs uploaded yet.")

else:
    st.sidebar.write("")