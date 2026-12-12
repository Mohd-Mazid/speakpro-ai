import os
from typing import Any
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_class=HTMLResponse)
def home():
    if os.path.exists("index.html"):
        with open("index.html", "r", encoding="utf-8") as f:
            html = f.read()
        html = html.replace("https://onrender.com", "/chat")
        html = html.replace("'https://speakpro-ai.' + 'https://onrender.com'", "'/chat'")
        return html
    return "<h1>SpeakPro AI Server is Live!</h1>"

class ChatRequest(BaseModel):
    user_id: str = "guest"
    message: str
    target_language: Any = "English (India - Hinglish Help)"
    is_pro: bool = False

@app.post("/")
@app.post("/chat")
async def chat_endpoint(req: ChatRequest):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {"reply": "⚠️ Render mein GEMINI_API_KEY missing hai!"}

    lang = req.target_language[0] if isinstance(req.target_language, list) else str(req.target_language)

    try:
        client = genai.Client(api_key=api_key)
        if "Hinglish" in lang:
            prompt = (
                "You are 'SpeakPro AI Teacher', a friendly spoken English tutor for Indian learners. "
                "IMPORTANT: Do NOT use any markdown symbols like *, **, ***, #, or ---. Write in clean plain text only. "
                "1. Gently correct any grammar or spelling mistakes in the user's message. "
                "2. Explain the correction simply in Hinglish (Hindi + English). "
                "3. Reply naturally in English and ask a short follow-up question. "
                f"\nUser said: {req.message}"
            )
        else:
            prompt = (
                f"You are 'SpeakPro Global AI Tutor', an expert language coach teaching {lang}. "
                "IMPORTANT: Do NOT use any markdown symbols like *, **, ***, #, or ---. Write in clean plain text only. "
                f"1. Gently correct any grammar mistakes in the user's {lang} sentence. "
                "2. Explain the correction clearly in simple English. "
                f"3. Reply naturally in {lang} and ask a short follow-up question. "
                f"\nUser said: {req.message}"
            )

        last_err = ""
        for model_name in ["gemini-3.5-flash-lite", "gemini-3.8-flash"]:
            try:
                response = client.models.generate_content(model=model_name, contents=prompt)
                clean_reply = response.text.replace("*", "").replace("#", "").strip()
                return {"reply": clean_reply}
            except Exception as inner_e:
                last_err = str(inner_e)
                continue
        return {"reply": f"AI Model Error: {last_err}"}
    except Exception as e:
        return {"reply": f"Server Error: {str(e)}"}








