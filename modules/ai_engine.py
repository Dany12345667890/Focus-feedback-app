import os
from dotenv import load_dotenv
from openai import OpenAI
import pandas as pd
from datetime import datetime

# Load environment variables from .env file
load_dotenv()

# Initialize OpenAI client with API key
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def clean_text(text):
    if not isinstance(text,str):
        return ""
    return text.strip().replace("\n", "")

def ai_feedback(task, focus_level, notes):
    task = clean_text(task)
    notes = clean_text(notes)

    prompt = f""" You are an Ai productivity coach. The user just completed a focus session.
    Task: {task}
    Focus Level: {focus_level}/10
    Notes: {notes}
    
    Your Job:
    1. Give one line summary.
    2. Give exact 2 improvements for next session
    3. Give 1 encouraging insight.

    Be concise and helpful.
    """
    #Call the model 
    response = client.chat.completions.create(
        model = "gpt-4o-mini",
        messages = [{"role": "user", "content": prompt}],
        max_tokens = 150
    )

    return response.choices[0].message.content.strip()

