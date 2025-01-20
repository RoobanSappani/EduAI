import os
from dotenv import load_dotenv

import streamlit as st
from vector_database import *
from user_login_info import *
from ui import *
from htr_ocr import *
from utils import *

def init_session():

    if "pdfs" not in st.session_state:
        st.session_state["pdfs"] = False
    
    if "vb_manager" not in st.session_state:
        st.session_state["vb_manager"] = VectorDatabase()

    if "user_login_manager" not in st.session_state:
        st.session_state["user_login_manager"] = UserLogin()
    
    if "ui_manager" not in st.session_state:
        st.session_state["ui_manager"] = UI(st.session_state["user_login_manager"])

    if "supabase_client" not in st.session_state:
        st.session_state["supabase_client"] = get_supabase_client()

def main():

    # st.set_page_config(layout="wide")
    load_dotenv()
    init_session()

    st.session_state["ui_manager"].run()

if __name__ == "__main__":
    
    main()