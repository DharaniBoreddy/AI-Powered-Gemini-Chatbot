
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from chatbot import generate_response

app = FastAPI(title="AI Chatbot")


# Static files
app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)


# HTML templates
templates = Jinja2Templates(directory="templates")


# Store conversation history
chat_history = {}


# Request model
class ChatRequest(BaseModel):
    message: str
    session_id: str


# Home page
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )


# Chat API
@app.post("/chat")
async def chat(request: ChatRequest):

    session_id = request.session_id
    user_message = request.message.strip()

    if not user_message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    if len(user_message) > 4000:
        raise HTTPException(
            status_code=400,
            detail="Message is too long"
        )

    if session_id not in chat_history:
        chat_history[session_id] = []

    history = chat_history[session_id]

    history.append({
        "role": "user",
        "content": user_message
    })

    try:

        ai_response = generate_response(history)

        if not ai_response:
            raise ValueError("Empty AI response")

        history.append({
            "role": "assistant",
            "content": ai_response
        })

        return {
            "response": ai_response,
            "session_id": session_id
        }

    except Exception as e:

        # Remove unanswered user message
        history.pop()

        print("Gemini Error:", str(e))

        raise HTTPException(
            status_code=502,
            detail="Unable to generate AI response. Please try again."
        )


# Clear chat API
@app.post("/clear")
async def clear_chat(request: ChatRequest):

    chat_history.pop(request.session_id, None)

    return {
        "message": "Chat cleared successfully"
    }
