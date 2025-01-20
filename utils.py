
from supabase import create_client, Client
import os

from constants import *

def get_supabase_client():

    supabase_url = os.getenv("supabase_url")
    supabase_key = os.getenv("supabase_key")

    supabase_client = create_client(supabase_url, supabase_key)
    
    return supabase_client

def get_file_types(files):

    file_types = {}
    for file in files:
        file_types[file] = FILE_TYPE_MAPPINGS[file.name.split('.')[-1]]

    return file_types
        