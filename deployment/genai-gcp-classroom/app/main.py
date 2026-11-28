import os
import logging
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from app.llm import generate_response
 
load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
app = FastAPI(title="AI Customer Support Assistant",
              version=APP_VERSION)
STATIC_DIR = Path(__file__).parent / "static"
 
class ChatRequest(BaseModel):
    # Reject empty or excessively long input.
    message: str = Field(min_length=1, max_length=4000)
 
@app.get("/")
def home():
    return FileResponse(STATIC_DIR / "index.html")
 
@app.get("/health")
def health():
    return {"status": "healthy", "version": APP_VERSION}
 
@app.post("/chat")
async def chat(request: ChatRequest):
    try:
        answer = await generate_response(request.message)
        return {"response": answer, "version": APP_VERSION}
    except Exception:
        logger.exception("LLM request failed")
        raise HTTPException(
            status_code=502,
            detail="AI service temporarily unavailable"
        )
