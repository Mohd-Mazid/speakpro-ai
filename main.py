import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from google import genai

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"status": "SpeakPro AI Global Server is Live!"}

class ChatRequest(BaseModel):
    user_id: str = "guest"
    message: str
    target_language: str = "English (India - Hinglish Help)"
    is_pro: bool = False

@app.post("/chat")
async def chat_endpoint(req: ChatRequest):
    if "Hinglish" in req.target_language:
        prompt = (
            "You are 'SpeakPro AI Teacher', a friendly spoken English tutor for Indian learners. "
            "1. Gently correct any grammar mistakes in the user's message. "
            "2. Explain the correction simply in Hinglish (Hindi + English). "
            "3. Reply naturally in English and ask a short follow-up question. "
            f"\nUser said: {req.message}"
        )
    else:
        prompt = (
            f"You are 'SpeakPro Global AI Tutor', an expert language coach teaching {req.target_language} to English speakers. "
            f"1. Gently correct any grammar or vocabulary mistakes in the user's {req.target_language} sentence. "
            "2. Explain the correction clearly in simple English. "
            f"3. Reply naturally in {req.target_language} (with English translation in brackets) and ask a short follow-up question to keep practicing. "
            f"\nUser said: {req.message}"
        )

    models = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]
    last_err = ""
    for m in models:
        try:
            response = client.models.generate_content(model=m, contents=prompt)
            return {"reply": response.text}
        except Exception as e:
            last_err = str(e)
            continue
    return {"reply": f"Server busy, please try again in 5 seconds. ({last_err})"}

