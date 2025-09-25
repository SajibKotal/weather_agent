from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncio
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import asyncio
from fastapi.responses import FileResponse, JSONResponse
from weather_agent import AskWeather
app = FastAPI()

# Enable CORS so frontend JS can access API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to your frontend URL for security
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files like css, js, images from /static
app.mount("/static", StaticFiles(directory="static"), name="static")

# Templates directory
templates = Jinja2Templates(directory="templates")
class ChatRequest(BaseModel):
    message: str

@app.get("/",response_class=HTMLResponse)
async def index(request: Request):
    # Render your chatbot frontend
    return templates.TemplateResponse("chatbot_index.html", {"request": request})

@app.post("/chat")
async def chat(request: ChatRequest):
    user_query = request.message

    response = await asyncio.to_thread(AskWeather.ask_weather, user_query)
    # print(response)
    return JSONResponse(content={"response": response})
    # return {"answer": answer}