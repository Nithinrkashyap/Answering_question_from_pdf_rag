import streamlit as st

# st.title("ChatGPT-style Submit Button Demo")

# user_input = st.text_input("Type your message...")

button_css = """
    [data-testid="stButton"]::before {
        content: "➤";
        color: green;
        margin-right: 0.5em;
    }
    """
st.markdown(button_css, unsafe_allow_html=True)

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
    st.success(f"Submitted: {user_input}")

