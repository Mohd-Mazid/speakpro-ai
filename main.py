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
        real_pay_link = "/".join(["https:/", "rzp.io", "rzp", "GXWpiks"])
        html = html.replace('href="https://rzp.io"', f'href="{real_pay_link}"')
        html = html.replace("https://onrender.com", "/chat")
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
        return {"reply": "Render mein GEMINI_API_KEY missing hai!"}

    lang = req.target_language[0] if isinstance(req.target_language, list) else str(req.target_language)

    try:
        client = genai.Client(api_key=api_key)
        if "Hinglish" in lang:
            prompt = (
                "You are 'SpeakPro AI Teacher', a fast, friendly spoken English conversation partner. "
                "STRICT RULE: Keep your entire reply ultra-short (maximum 2 short lines, under 30 words total). Do NOT use *, #, or markdown. "
                "Line 1: Quick correction in simple Hinglish (only if the user made a mistake). "
                "Line 2: Natural short English reply + 1 short question to keep chatting fast. "
                f"\nUser said: {req.message}"
            )
        else:
            prompt = (
                f"You are 'SpeakPro Global AI Tutor' for {lang}. "
                "STRICT RULE: Keep your entire reply ultra-short (maximum 2 short lines, under 30 words total). Do NOT use *, #, or markdown. "
                f"Line 1: Quick correction of user's {lang} in simple English (only if needed). "
                f"Line 2: Short natural reply in {lang} + 1 short question. "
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











