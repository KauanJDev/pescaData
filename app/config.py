import os
from dotenv import load_dotenv

load_dotenv()

def mongo_uri() -> str:
    return os.getenv("MONGO_URI")

def mongo_db_name() -> str:
    return os.getenv("MONGO_DATABASE")