import io
from tqdm import tqdm

import fitz
from PyPDF2 import PdfReader
from pptx import Presentation

from PIL import Image

import whisper
import soundfile as sf

from htr_ocr import *
from utils import *
from constants import *
from process_image import *

import glob

class ExtractText:

    def __init__(self, verbose = 0):

        self.model = whisper.load_model("small")
        self.htr_ocr_manager = HTROCR()
        self.image_processor = ProcessImage()

        self.all_texts = {
            "image" : {},
            "pdf" : {},
            "audio" : {},
            "ppt": {}
        }
        self.verbose = verbose

    def extract_pdf_as_imgs(self, file):
        
        if(self.verbose): print("Extracting pages as images...")

        with open("temp.pdf", "wb") as f:
            f.write(file.getvalue())
        
        pdf_document = fitz.open("temp.pdf")
        images = []

        # Loop through each page of the PDF
        for page_num in range(pdf_document.page_count):
            page = pdf_document.load_page(page_num)
            
            # Convert the page to an image
            pix = page.get_pixmap()
            img = Image.open(io.BytesIO(pix.tobytes()))  # Convert bytes to image
            
            images.append(img)

        self.images = images
        return images
    
    def extract_text_from_ppt(self, file):
        
        text = ""
        prs = Presentation(file)
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text += shape.text

        return text

    def extract_text_from_img(self, img):

        if(self.verbose): print("Extracting text from images...")

        line_images_bytes =  self.image_processor.run(img)

        line_texts = []
        print(f"Found {len(line_images_bytes)} lines...")
        
        for img_bytes in line_images_bytes:

            line_text = self.htr_ocr_manager.run(img_bytes)
            line_texts.append(line_text)

        return " ".join(line_texts)
    
    def extract_text_from_pdf(self, file):

        if(self.verbose): print("Extracting text from pdf...")
        
        if(isinstance(file, str)):
            pdf_file = open(file, "rb")
            reader = PdfReader(pdf_file)
        else:
            reader = PdfReader(file)

        text = "".join(page.extract_text() for page in reader.pages)

        return text
    
    def extract_text_from_audio(self, audio_file):
        
        if(self.verbose): print("Extracting text from audio (Speech to text)...")

        audio_data, samplerate = sf.read(audio_file)

        sf.write("temp.wav", audio_data, samplerate)
        result = self.model.transcribe("temp.wav")
        
        return result["text"]
    
    def run(self, files):

        if(self.verbose): print(f"Extracting text from {len(files)} files...")

        all_texts = ""

        for file in files:
            
            file_type = FILE_TYPE_MAPPINGS[file.name.split('.')[-1]]

            # if file is pdf
            if(file_type == "pdf"):
                text = self.extract_text_from_pdf(file)

                if(len(text) == 0):
                    page_images = self.extract_pdf_as_imgs(file)

                    for img in tqdm(page_images):
                        text = self.extract_text_from_img(img)

            if(file_type == "image"):
                img = [Image.open(file)]
                text = self.extract_text_from_img(img)

            if(file_type == "audio"):
                text = self.extract_text_from_audio(file)

            if(file_type == "ppt"):
                text = self.extract_text_from_ppt(file)

            self.all_texts[file_type][file.name] = text

            all_texts = all_texts + " " + text

        return all_texts