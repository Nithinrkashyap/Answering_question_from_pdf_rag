# # import os
# # from dotenv import load_dotenv
import streamlit as st

# # # I want to build a chat slidebar 
# # st.sidebar.title("Chat sidebar..")

# import streamlit as st

# print("Session state is: ",st.session_state)

# # # Initialize state
# if "sidebar_open" not in st.session_state:
#     st.session_state.sidebar_open = False

# print("Session state is: ",st.session_state)

# st.sidebar.write("Chats")
# sidebar_button = st.sidebar.button("💬", key="hamburger");

# print("Sidebar button is: ",sidebar_button)
# # # Hamburger button (using emoji as icon)
# # if st.sidebar.button("💬", key="hamburger"):
# #     print("Hamburger button clicked")
# #     print("Session state is: ",st.session_state)
# #     st.write(st.session_state)
#     # st.session_state.sidebar_open = not st.session_state.sidebar_open

# if sidebar_button:
#     print("Hamburger button clicked")
#     print("Session state is: ",st.session_state)
#     # st.write(st.session_state)
#     st.session_state.sidebar_open = not st.session_state.sidebar_open


# # # Show/hide sidebar content
# if st.session_state.sidebar_open:
#     # st.sidebar.title("Chats")
#     st.sidebar.write("Chat history or PDF selection goes here...")
# else:
#     st.sidebar.write("")  # Sidebar is empty (collapsed)



# # load_dotenv(dotenv_path="conf/.env")
# # print(os.getenv("OPENAIAPIKEY"))

# # print(os.getenv("MYSQL_USER"))

st.sidebar.link_button()