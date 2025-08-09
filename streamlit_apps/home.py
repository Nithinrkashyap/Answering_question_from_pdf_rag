import streamlit as st 
import webbrowser
from PIL import Image
import os
st.markdown(
    """
      <style>
       
        .stApp{
             background-color:red;
        }
        #home-page{
            color:black;
        }
       
      
      </style>
    """,
    unsafe_allow_html=True
)
st.title("🧠 This is my Rag application")


st.write("")
st.write("")
st.write("")
st.write("")
st.write("")

col1,col2,col3 = st.columns((1,2,1))

img_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "static", "images", "System_design_pdf_rag.png"))


with col2:
    if st.button("System design of Rag"):
        image = Image.open(img_path)
        st.image(image, caption="System Design")
        
st.write("")
st.write("")
st.write("")    


with col2:
    if st.button("Answer question by uploading the pdf"):
        webbrowser.open_new_tab("http://localhost:3000/answer-question")