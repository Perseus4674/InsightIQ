import google.generativeai as genai
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
MODEL_NAME = "gemini-2.0-flash"

def chat_with_dataset(df: pd.DataFrame, user_query: str) -> str:
    """
    Chats with the uploaded dataset using Gemini 2.0 Flash.
    The DataFrame is summarized and passed as structured context.
    """
    if df is None or df.empty:
        return "⚠️ Please upload a valid dataset before chatting."

    data_preview = df.head(10).to_markdown(index=False)

    prompt = f"""
    You are InsightIQ — an AI business data analyst.
    Analyze the following dataset context and answer the user's question with clarity.

    Dataset Columns:
    {', '.join(df.columns.tolist())}

    Dataset Preview (first 10 rows):
    {data_preview}

    User's Question:
    {user_query}

    Instructions:
    - Use the data context provided to infer the answer.
    - If the answer isn’t directly visible, give a reasoned approximation.
    - Keep the response concise, factual, and business-relevant.
    """

    try:
        response = genai.GenerativeModel(MODEL_NAME).generate_content(prompt)
        return response.text
    except Exception as e:
        return f"⚠️ Chat error: {e}"
