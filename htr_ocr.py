import fitz

from PIL import Image
import cv2

import streamlit as st

import os
import io
import numpy as np
import json
from tqdm import tqdm
import time

from google.cloud import vision
import google.generativeai as genai

from prompt_templates import *
from utils import *

from google.oauth2 import service_account
import json

class HTROCR:

    def __init__(self, verbose = 0):

        self.img_context = vision.ImageContext(language_hints=["en"]) 

        if "supabase_client" not in st.session_state:
            self.supabase_client = get_supabase_client()
        else:
            self.supabase_client = st.session_state["supabase_client"]

        response = self.supabase_client.storage.from_("EduAICreds").download(
                                                        "gc_vision_creds.json"
                                                    )
        creds_dict = json.loads(response)

        # Authenticate using the credentials
        creds = service_account.Credentials.from_service_account_info(creds_dict)
        self.client = vision.ImageAnnotatorClient(credentials = creds)

        genai.configure(api_key=os.getenv("google_gemini_api_key"))
        self.llm_model = genai.GenerativeModel(model_name = "gemini-1.5-flash",
                                               system_instruction="""You are an OCR output text correcter. 
                                                              Your job is to correc the text given as an output from another OCR model.""")

        self.verbose = verbose
    
    def correct_htr_text(self, text):

        if(self.verbose): print("Correcting OCR/HTR output...")
        text = text.replace("\n", "")
        prompt = htr_correction_template.format(final_text = text)
        output = self.llm_model.generate_content(prompt).text

        return output

    def run(self, img_bytes):

        if(self.verbose): print("Performing OCR/HTR on images...")

        gcv_image = vision.Image(content=img_bytes)

        # Perform text detection
        response = self.client.text_detection(image=gcv_image, 
                                              image_context = self.img_context)
        annotations = response.text_annotations

        # Extract and add the detected text
        if annotations:
            text = annotations[0].description
            return self.correct_htr_text(text)
        
        else: return ""                




