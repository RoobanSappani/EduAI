from langchain.embeddings import HuggingFaceEmbeddings

EMBEDDINGS_MODEL = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

IMAGE_FORMATS = ["png", "jpeg", "jpg"]
AUDIO_FORMATS = ["wav", "mp3"]
PDF_FORMATS = ["pdf"]
TEXT_FORMATS = ["txt"]

FILE_TYPE_MAPPINGS = {

    "png" : "image",
    "jpeg" : "image",
    "jpg" : "image",

    "mp3" : "audio",
    "wav" : "audio",

    "pdf" : "pdf",
    "txt" : "text",

    "ppt" : "ppt",
    "pptx": "ppt"
    
}