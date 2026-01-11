import os
import time
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
model = genai.GenerativeModel("gemini-2.0-flash")

# -------------------------------------------------
# Retry Wrapper
# -------------------------------------------------
def safe_generate(prompt, retries=3, delay=10):
    for attempt in range(retries):
        try:
            response = model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            if "429" in str(e):
                time.sleep(delay)
            else:
                return f"⚠️ Error: {e}"
    return "⚠️ Gemini unavailable after multiple retries."

# -------------------------------------------------
# Generate Insight Summary
# -------------------------------------------------
def generate_ai_summary(df):
    data_preview = df.head(10).to_markdown(index=False)
    prompt = f"""
    You are a professional data analyst.
    Analyze the following dataset and provide a concise 3-sentence summary highlighting:
    - Key patterns or correlations
    - Any outliers or anomalies
    - Business implications or recommendations.

    Dataset Preview:
    {data_preview}

    Write your insights in natural language, suitable for executives:
    """
    result = safe_generate(prompt)
    return result

# -------------------------------------------------
# Chat About the Data
# -------------------------------------------------
def generate_ai_chat_response(df, user_query):
    data_preview = df.head(15).to_markdown(index=False)
    prompt = f"""
    You are an AI business data assistant.
    The user asked: "{user_query}"

    Based on the dataset below, provide a direct, data-driven answer.
    Focus on factual analysis and avoid generic statements.

    Dataset:
    {data_preview}
    """
    result = safe_generate(prompt)
    return result
