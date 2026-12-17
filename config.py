import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
HINDSIGHT_API_KEY = os.getenv("HINDSIGHT_API_KEY")
HINDSIGHT_API_URL = os.getenv("HINDSIGHT_API_URL")
HINDSIGHT_BANK_ID = os.getenv("HINDSIGHT_BANK_ID")

groq_client = Groq(api_key=GROQ_API_KEY)