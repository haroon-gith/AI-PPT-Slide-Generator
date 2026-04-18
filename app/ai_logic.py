"""
AI Logic - Simple aur Clean Version
Is file mein AI text ko slides mein convert karta hai
"""

import json
import re
import os
import logging
from typing import List, Dict, Any
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from dotenv import load_dotenv

# Logging setup
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

# Environment variables load karna
load_dotenv()


# ============ Available Themes ============
AVAILABLE_THEMES = [
    "professional", "modern_dark", "ocean_blue", "forest_green",
    "sunset_orange", "royal_purple", "elegant_gold", "minimal_white",
    "corporate_blue", "tech_blue", "medical_white", "academic_blue",
]


def suggest_theme_from_text(text: str) -> str:
    """Text ko dekh kar best theme suggest karta hai"""
    text_lower = text.lower()
    
    theme_keywords = {
        "tech_blue": ["technology", "software", "app", "programming", "code", "digital"],
        "medical_white": ["medical", "health", "doctor", "patient", "hospital", "disease"],
        "academic_blue": ["research", "study", "education", "university", "thesis", "academic"],
        "corporate_blue": ["business", "company", "corporate", "enterprise", "management"],
        "forest_green": ["nature", "environment", "green", "eco", "plant", "wildlife"],
        "modern_dark": ["tech", "innovation", "future", "modern", "advanced"],
        "elegant_gold": ["wedding", "celebration", "event", "party", "ceremony"],
        "sunset_orange": ["creative", "design", "art", "marketing", "energy"],
        "royal_purple": ["luxury", "premium", "exclusive", "high-end", "vip"],
    }
    
    best_theme = "professional"
    best_score = 0
    
    for theme, keywords in theme_keywords.items():
        score = sum(1 for keyword in keywords if keyword in text_lower)
        if score > best_score:
            best_score = score
            best_theme = theme
    
    logger.info(f"✅ Selected theme: {best_theme}")
    return best_theme


def clean_json_response(text: str) -> str:
    """AI ka response clean karta hai - sirf JSON nikalta hai"""
    if not text:
        return ""
    
    text = re.sub(r'^```json\s*', '', text.strip())
    text = re.sub(r'\s*```$', '', text.strip())
    
    start = text.find('{')
    end = text.rfind('}')
    
    if start != -1 and end != -1:
        return text[start:end+1]
    
    return text


def generate_slides_from_text(
    user_text: str,
    min_slides: int = 5,
    max_slides: int = 12
) -> Dict[str, Any]:
    """⭐ MAIN FUNCTION - Text ko slides mein convert karta hai"""
    
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        logger.error("❌ GROQ_API_KEY nahi mila .env file mein!")
        return create_error_response("GROQ_API_KEY missing in .env file")
    
    lines = [line.strip() for line in user_text.strip().split('\n') if line.strip()]
    title = lines[0][:80] if lines else "Presentation"
    subtitle = lines[1][:100] if len(lines) > 1 else ""
    
    prompt = f"""You are a presentation expert. Convert this text into PowerPoint slides.

CRITICAL RULES:
1. Create {min_slides} to {max_slides} slides
2. EVERY slide MUST have content
3. Each slide MUST have 3-5 bullet points
4. Use ALL the information from the text
5. Respond ONLY with valid JSON
6. Escape quotes inside JSON with backslash (\\")
7. DO NOT include trailing commas

INPUT TEXT:
{user_text}

OUTPUT FORMAT (JSON only):
{{
  "slides": [
    {{
      "title": "Slide Title Here",
      "content": [
        {{"type": "bullet", "text": "First detailed point"}},
        {{"type": "bullet", "text": "Second detailed point"}},
        {{"type": "bullet", "text": "Third detailed point"}}
      ],
      "image_keyword": "relevant keyword"
    }}
  ]
}}"""
    
    try:
        llm = ChatGroq(
            api_key=api_key,
            model="llama-3.3-70b-versatile",
            temperature=0.2
        )
        
        logger.info("🤖 AI se slides generate kar rahe hain...")
        response = llm.invoke(prompt)
        raw_text = response.content
        
        clean_text = clean_json_response(raw_text)
        
        try:
            data = json.loads(clean_text)
            slides = data.get("slides", [])
            
            valid_slides = []
            for slide in slides:
                if slide.get("content") and len(slide["content"]) > 0:
                    valid_slides.append(slide)
            
            if len(valid_slides) == 0:
                raise ValueError("No valid slides generated")
            
            logger.info(f"✅ {len(valid_slides)} slides successfully generated!")
            
            return {
                "success": True,
                "slides": valid_slides,
                "presentation_title": title,
                "presentation_subtitle": subtitle,
                "total_slides": len(valid_slides),
                "suggested_theme": suggest_theme_from_text(user_text)
            }
            
        except json.JSONDecodeError as e:
            logger.error(f"❌ JSON parse error: {e}")
            logger.error(f"Raw response: {clean_text[:500]}")
            return create_error_response(f"Invalid JSON from AI: {str(e)}")
    
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        return create_error_response(str(e))


def create_error_response(error_msg: str) -> Dict[str, Any]:
    """Error hone par ye response bhejta hai"""
    return {
        "success": False,
        "error": error_msg,
        "slides": [{
            "title": "Error Occurred",
            "content": [
                {"type": "bullet", "text": f"Error: {error_msg}"},
                {"type": "bullet", "text": "Please check your GROQ_API_KEY in .env file"},
                {"type": "bullet", "text": "Make sure your text is at least 50 characters"},
            ],
            "image_keyword": "error"
        }],
        "presentation_title": "Error",
        "presentation_subtitle": "",
        "total_slides": 1,
        "suggested_theme": "professional"
    }


def create_presentation(
    user_text: str,
    theme_name: str = None,
    min_slides: int = 5,
    max_slides: int = 12,
    title_font_size: int = 32,
    bullet_font_size: int = 18
) -> Dict[str, Any]:
    """🎯 COMPLETE FUNCTION - Text se PowerPoint tak"""
    
    logger.info("=" * 50)
    logger.info("STEP 1: AI Processing...")
    logger.info("=" * 50)
    
    ai_result = generate_slides_from_text(user_text, min_slides, max_slides)
    
    if not ai_result.get("success"):
        return ai_result
    
    if not theme_name or theme_name == "auto":
        theme_name = ai_result.get("suggested_theme", "professional")
    
    if theme_name not in AVAILABLE_THEMES:
        logger.warning(f"Invalid theme '{theme_name}', using 'professional'")
        theme_name = "professional"
    
    logger.info("=" * 50)
    logger.info(f"STEP 2: Building PowerPoint (Theme: {theme_name})...")
    logger.info("=" * 50)
    
    # FIXED: Correct import path
    from app.ppt_builder import build_powerpoint
    
    file_path = build_powerpoint(
        slides=ai_result["slides"],
        theme_name=theme_name,
        title_font_size=title_font_size,
        bullet_font_size=bullet_font_size
    )
    
    logger.info("=" * 50)
    logger.info("✅ SUCCESS!")
    logger.info(f"📁 File: {file_path}")
    logger.info(f"🎨 Theme: {theme_name}")
    logger.info(f"📊 Slides: {ai_result['total_slides']}")
    logger.info("=" * 50)
    
    return {
        "success": True,
        "file_path": file_path,
        "presentation_title": ai_result["presentation_title"],
        "presentation_subtitle": ai_result["presentation_subtitle"],
        "slides_count": ai_result["total_slides"],
        "theme_used": theme_name
    }