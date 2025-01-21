
import time
import json
import io

import streamlit as st

import supabase
import google.generativeai as genai

from utils import *
from prompt_templates import *

class LLMChat:

    def __init__(self, username, chat_history_window_n = 5):
        
        if "supabase_client" not in st.session_state:
            self.supabase_client = get_supabase_client()
        else:
            self.supabase_client = st.session_state["supabase_client"]

        self.username = username

        self.history = self.download_history()

        genai.configure(api_key=os.getenv("google_gemini_api_key"))
        llm_model = genai.GenerativeModel(model_name = "gemini-1.5-flash",
                                          system_instruction="""You are an Education AI Assistant. 
                                                              Your job is to help students with their courses, schedules etc""")
        self.chat = llm_model.start_chat(
                history=self.history
            )
        
        self.chat_history_window_n = chat_history_window_n

    def download_history(self):

        try:
            response = self.supabase_client.storage.from_("EduAICreds").download(
                                                        f"{self.username}.json"
                                                    )
            history = json.loads(response)
        
        except Exception as e:
            
            history = []

        return history       
     
    def update_history(self):

        json_data = json.dumps(self.history)
        json_stream = io.BytesIO(json_data.encode('utf-8'))

        response = supabase.storage.from_("EduAICreds").upload(
                    path=f"chat_history/{self.username}.json",
                    file=json_stream,
                    file_options={'content-type': 'application/json'}
                )
        
    def format_bullet_points(self, text):

        # Split the string on the asterisk while preserving the text before the first *
        parts = text.split('*')
        formatted_text = parts[0].strip()  # First part is normal text
        for part in parts[1:]:
            formatted_text += f"\n- {part.strip()}"  # Add a dash and newline for bullet points
        return formatted_text

    def response_generator(self, query):
        
        matches = []
        matches = st.session_state["vb_manager"].query_vector_database(query)

        context = ""
        for i, (doc, score) in enumerate(matches, start=1):
            
            context += f"\n{i}. "
            context += doc.page_content

        chat_history = [str(chat) for chat in self.history[-self.chat_history_window_n:]]

        prompt = llm_context_query_template.format(context = context,
                                                    query = query,
                                                    chat_history = chat_history)
        
        # response = st.session_state["llm_model"].generate_content(prompt).text
        response = self.chat.send_message(prompt).text

        response = self.format_bullet_points(response)

        self.history.append({"role": "user", "parts": query})
        self.history.append({"role": "model", "parts": response})
                            
        for word in response.split():
            yield word + " "
            time.sleep(0.05)
