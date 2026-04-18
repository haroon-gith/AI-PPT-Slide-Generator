"""
Main Server - Simple aur Clean Version
Ye file FastAPI server run karti hai
"""

import os
import logging
import sys
import uvicorn
from fastapi import FastAPI, HTTPException, Form, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Current folder ko path mein shamil karna
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Hamari files se functions import (Sahi tarika)
from app.ai_logic import create_presentation, suggest_theme_from_text, AVAILABLE_THEMES
from app.ppt_builder import THEMES, build_powerpoint

# Logging setup
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


# ============ FastAPI App Setup ============
app = FastAPI(
    title="AI Slide Generator",
    description="Text ko beautiful presentations mein convert karo",
    version="1.0.0"
)

# CORS enable (frontend se connect hone ke liye)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============ Folders Setup ============
os.makedirs("static", exist_ok=True)
os.makedirs("frontend", exist_ok=True)

# Static files mount (CSS, JS, generated PPTs)
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/frontend", StaticFiles(directory="frontend"), name="frontend")


# ============ Routes/Endpoints ============

@app.get("/", response_class=HTMLResponse)
async def home():
    """Home page - Frontend serve karta hai"""
    index_path = "frontend/index.html"
    
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return f.read()
    
    return """
    <html>
        <body style="font-family: Arial; padding: 40px; text-align: center;">
            <h1>🎨 AI Slide Generator</h1>
            <p>Frontend file (index.html) not found!</p>
            <p>Please add <code>frontend/index.html</code></p>
            <hr>
            <h3>Available Endpoints:</h3>
            <ul style="list-style: none;">
                <li>📚 <a href="/docs">/docs</a> - API Documentation</li>
                <li>🎨 <a href="/themes">/themes</a> - All Themes</li>
                <li>💚 <a href="/health">/health</a> - Health Check</li>
            </ul>
        </body>
    </html>
    """


@app.get("/health")
async def health_check():
    """Health check - Server chal raha hai ya nahi"""
    return {
        "status": "healthy",
        "message": "AI Slide Generator is running!",
        "version": "1.0.0",
        "total_themes": len(AVAILABLE_THEMES),
        "groq_api": bool(os.getenv("GROQ_API_KEY")),
    }


@app.get("/themes")
async def get_all_themes():
    """🎨 Saare available themes return karta hai"""
    themes_list = []
    
    for theme_id in AVAILABLE_THEMES:
        theme = THEMES.get(theme_id, {})
        themes_list.append({
            "id": theme_id,
            "name": theme.get("name", theme_id),
            "font": theme.get("font", "Arial"),
        })
    
    return {
        "total_themes": len(themes_list),
        "themes": themes_list
    }


@app.post("/suggest-theme")
async def suggest_theme(text: str = Form(...)):
    """🎯 Text ke basis par best theme suggest karta hai"""
    if not text or len(text.strip()) < 10:
        raise HTTPException(status_code=400, detail="Text too short")
    
    suggested = suggest_theme_from_text(text)
    theme_info = THEMES.get(suggested, {})
    
    return {
        "suggested_theme": suggested,
        "theme_name": theme_info.get("name", suggested),
        "message": "Theme suggested based on content keywords"
    }


@app.post("/generate")
async def generate_presentation(
    request: Request,
    text: str = Form(..., description="Your content text"),
    theme: str = Form("auto", description="Theme name or 'auto'"),
    min_slides: int = Form(5, ge=3, le=15),
    max_slides: int = Form(12, ge=5, le=20),
    title_font_size: int = Form(32, ge=20, le=48),
    bullet_font_size: int = Form(18, ge=14, le=28),
):
    """🎯 MAIN ENDPOINT - Presentation generate karta hai"""
    
    # Validation
    if not text or len(text.strip()) < 50:
        raise HTTPException(
            status_code=400,
            detail="Text too short! Minimum 50 characters required."
        )
    
    if max_slides < min_slides:
        raise HTTPException(
            status_code=400,
            detail="max_slides must be >= min_slides"
        )
    
    try:
        logger.info("=" * 50)
        logger.info("🚀 New presentation request")
        logger.info(f"📝 Text length: {len(text)} characters")
        logger.info(f"🎨 Theme: {theme}")
        logger.info(f"📊 Slides: {min_slides}-{max_slides}")
        logger.info("=" * 50)
        
        # Generate presentation
        result = create_presentation(
            user_text=text,
            theme_name=theme if theme != "auto" else None,
            min_slides=min_slides,
            max_slides=max_slides,
            title_font_size=title_font_size,
            bullet_font_size=bullet_font_size
        )
        
        if not result.get("success"):
            raise HTTPException(
                status_code=500,
                detail=result.get("error", "Unknown error")
            )
        
        # Build download URL
        filename = os.path.basename(result["file_path"])
        base_url = str(request.base_url).rstrip("/")
        download_url = f"{base_url}/static/{filename}"
        
        logger.info(f"✅ Success! File: {filename}")
        
        return {
            "status": "success",
            "message": "Presentation created successfully!",
            "download_url": download_url,
            "filename": filename,
            "slides_count": result["slides_count"],
            "theme_used": result["theme_used"],
            "presentation_title": result["presentation_title"],
            "presentation_subtitle": result["presentation_subtitle"],
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/download/{filename}")
async def download_file(filename: str):
    """📥 Generated file ko download karne ke liye"""
    # Security check
    if ".." in filename or "/" in filename or "\\" in filename:
        raise HTTPException(status_code=400, detail="Invalid filename")
    
    if not filename.endswith(".pptx"):
        raise HTTPException(status_code=400, detail="Only .pptx files allowed")
    
    filepath = os.path.join("static", filename)
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail=f"File not found: {filename}")
    
    return FileResponse(
        filepath,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        filename=filename
    )


# ============ Run Server ============
if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🚀 AI Slide Generator Server")
    print("=" * 60)
    print("🌐 Server: http://127.0.0.1:8000")
    print("📚 API Docs: http://127.0.0.1:8000/docs")
    print("🎨 Themes: http://127.0.0.1:8000/themes")
    print("💚 Health: http://127.0.0.1:8000/health")
    print("=" * 60 + "\n")
    
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )