import os
import streamlit as st
from dotenv import load_dotenv

from user_login_info import *
from vector_database import *
from constants import *
from llm_chat import *

import soundfile as sf
import whisper

class UI:

    def __init__(self, user_login_manager):

        x = 1
        
    def add_header(self):
        logo_url = "https://raw.githubusercontent.com/RoobanSappani/TestRagProject/refs/heads/main/logo.png"
        st.markdown(
            f"""
            <div style="display: flex; align-items: center;">
                <img src="{logo_url}" alt="Logo" style="height: 50px; margin-right: 10px;">
                <h1 style="display: inline;">MeritoBuddy AI</h1>
            </div>
            """,
            unsafe_allow_html=True
        )

    def set_page(self, page):
        st.session_state.page = page

    def check_logged_in(self):

        if(st.session_state["logged_in"]):
            return True
        return False

    def login_page(self):

        self.add_header()
        st.subheader("Login")
        
        # Login form
        username_mail_id = st.text_input("Enter your mail address or username")
        password = st.text_input("Password", type="password")

        # Handle login
        if st.button("Login"):
            if st.session_state["user_login_manager"].login_user(username_mail_id, password):
                st.success("Logged in successfully!")
                st.session_state["logged_in"] = True
                st.session_state["username"] = username_mail_id
                return
            else:
                st.error("Invalid mail/username or password.")

        # Link to Signup page
        st.write("Don't have an account?")
        st.button("Create an account", on_click=self.set_page, args=['signup'])
        
    def signup_page(self):
        
        self.add_header()
        st.subheader("Signup")
        
        # Signup form
        mail_id = st.text_input("Enter your E-Mail")
        username = st.text_input("Enter your Username")
        password = st.text_input("Password", type="password")

        # Handle signup
        if st.button("Sign Up"):
            result = st.session_state["user_login_manager"].create_user(mail_id, username, password)

            if result is True:
                st.success("User created successfully!")
                st.session_state["logged_in"] = True
                st.session_state["username"] = username
                return
            elif result is False:
                st.error("Mail/Username already exists.")
            else:
                st.error("Error creating user. Please try again.")
            
        # Link to Login page
        st.write("Already have an account?")
        st.button("Back to Login", on_click=self.set_page, args=['login'])

    def chat_ui(self):
        
        if "llm_chat_manager" not in st.session_state:
            st.session_state["llm_chat_manager"] = LLMChat(st.session_state['username'])

        self.add_header()
        st.sidebar.text(f"Logged in as: {st.session_state['username']}")

        uploaded_files = st.sidebar.file_uploader("Supported file types: 📄, 🖼️, 🎵", accept_multiple_files=True)
        
        if st.sidebar.button("Process Files"):
            st.session_state["vb_manager"].create_vector_database(uploaded_files)
            st.sidebar.success("PDFs processed and vector store created!")
            st.session_state["pdfs"] = True
            
        # Initialize chat history
        if "messages" not in st.session_state:
            st.session_state.messages = []

        # Display chat messages from history on app rerun
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # Accept user input
        if query := st.chat_input("Ask me anything, very ambitious at the moment"):
            # Add user message to chat history
            st.session_state.messages.append({"role": "user", "content": query})

            # Display user message in chat message container
            with st.chat_message("user"):
                st.markdown(query)

            # Display assistant response in chat message container
            with st.chat_message("assistant"):
                response = st.write_stream(st.session_state["llm_chat_manager"].response_generator(query))

            # Add assistant response to chat history
            st.session_state.messages.append({"role": "assistant", "content": response})

    def run(self):

        # Page navigation
        if "page" not in st.session_state:
            st.session_state.page = "login"
        
        if "logged_in" not in st.session_state:
            st.session_state.logged_in = False

        if not st.session_state["logged_in"]:
            if st.session_state.page == "login":
                self.login_page()
            elif st.session_state.page == "signup":
                self.signup_page()
        else:
            self.chat_ui()
