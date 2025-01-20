import os
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import FAISS

from PyPDF2 import PdfReader

from constants import *
from htr_ocr import *
from extract_text import *

class VectorDatabase:

    def __init__(self, embeddings_model = None, chunk_size = 1000, chunk_overlap_size = 200):

        if(embeddings_model):
            self.embeddings_model = embeddings_model
        else: self.embeddings_model = EMBEDDINGS_MODEL

        self.chunk_size = chunk_size
        self.chunk_overlap_size = chunk_overlap_size
        
        self.files = []
        self.chunks = []

        self.vector_db = None

        self.text_extractor = ExtractText()

    def chunk_texts(self, text = None):
        
        ### need intelligent chunking (like page wise)

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap_size
            )
        
        if(text):
            return text_splitter.split_text(text)
        
        else:
            return text_splitter.split_text(" ".join(self.files))

    def create_vector_database(self, files):
        
        all_extracted_texts = self.text_extractor.run(files)
        chunks = self.chunk_texts(all_extracted_texts)
        self.chunks += chunks
        self.vector_db = FAISS.from_texts(chunks, self.embeddings_model)
        print("Created Vector Database")

    def update_vector_database(self, chunks):
        
        ### need to create a better logic to update current db.
        self.vector_db = FAISS.from_texts(self.chunks + chunks, self.embeddings_model)

    def query_vector_database(self, query, top_k=3):
        
        docs_with_scores = self.vector_db.similarity_search_with_score(query, k=top_k)
        return docs_with_scores
