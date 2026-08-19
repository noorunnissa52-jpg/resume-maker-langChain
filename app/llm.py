import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()


def get_llm():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key == "your_google_gemini_api_key_here":
        raise RuntimeError(
            "GOOGLE_API_KEY is missing. Create a .env file from .env.example "
            "and add your Gemini API key."
        )

    return ChatGoogleGenerativeAI(
        model=os.getenv("MODEL_NAME", "gemini-3.6-flash"),
        google_api_key=api_key,
        temperature=0.2,
    )
