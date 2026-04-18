"""
PPT Builder - Simple aur Clean Version
Is file mein PowerPoint presentation banate hain
"""

import os
import uuid
import logging
from typing import List, Dict, Any
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

# Logging setup
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


# ============ Theme Configurations (Sirf 12 best themes) ============
THEMES = {
    "professional": {
        "name": "Professional Blue",
        "font": "Calibri",
        "bg": RGBColor(255, 255, 255),          # White
        "title": RGBColor(0, 51, 102),          # Dark Blue
        "bullet": RGBColor(50, 50, 50),         # Dark Gray
        "accent": RGBColor(0, 120, 215),        # Blue
    },
    "modern_dark": {
        "name": "Modern Dark",
        "font": "Segoe UI",
        "bg": RGBColor(30, 30, 35),             # Dark Gray
        "title": RGBColor(255, 255, 255),       # White
        "bullet": RGBColor(220, 220, 220),      # Light Gray
        "accent": RGBColor(96, 165, 250),       # Light Blue
    },
    "ocean_blue": {
        "name": "Ocean Blue",
        "font": "Segoe UI",
        "bg": RGBColor(240, 248, 255),          # Light Blue
        "title": RGBColor(0, 71, 171),          # Deep Blue
        "bullet": RGBColor(44, 62, 80),         # Dark Blue Gray
        "accent": RGBColor(30, 144, 255),       # Dodger Blue
    },
    "forest_green": {
        "name": "Forest Green",
        "font": "Segoe UI",
        "bg": RGBColor(245, 255, 250),          # Mint Cream
        "title": RGBColor(22, 101, 52),         # Dark Green
        "bullet": RGBColor(45, 55, 72),         # Slate Gray
        "accent": RGBColor(34, 197, 94),        # Green
    },
    "sunset_orange": {
        "name": "Sunset Orange",
        "font": "Segoe UI",
        "bg": RGBColor(255, 250, 245),          # Seashell
        "title": RGBColor(204, 85, 0),          # Dark Orange
        "bullet": RGBColor(60, 60, 60),         # Charcoal
        "accent": RGBColor(255, 140, 0),        # Dark Orange
    },
    "royal_purple": {
        "name": "Royal Purple",
        "font": "Segoe UI",
        "bg": RGBColor(250, 245, 255),          # Lavender Blush
        "title": RGBColor(88, 28, 135),         # Purple
        "bullet": RGBColor(55, 48, 70),         # Dark Purple
        "accent": RGBColor(147, 51, 234),       # Violet
    },
    "elegant_gold": {
        "name": "Elegant Gold",
        "font": "Segoe UI",
        "bg": RGBColor(255, 253, 247),          # Ivory
        "title": RGBColor(120, 80, 20),         # Brown Gold
        "bullet": RGBColor(60, 50, 40),         # Dark Brown
        "accent": RGBColor(218, 165, 32),       # Goldenrod
    },
    "minimal_white": {
        "name": "Minimal White",
        "font": "Arial",
        "bg": RGBColor(255, 255, 255),          # Pure White
        "title": RGBColor(0, 0, 0),             # Black
        "bullet": RGBColor(80, 80, 80),         # Gray
        "accent": RGBColor(100, 100, 100),      # Medium Gray
    },
    "corporate_blue": {
        "name": "Corporate Blue",
        "font": "Calibri",
        "bg": RGBColor(245, 248, 250),          # Light Blue Gray
        "title": RGBColor(13, 71, 161),         # Corporate Blue
        "bullet": RGBColor(50, 50, 50),         # Dark Gray
        "accent": RGBColor(25, 118, 210),       # Blue
    },
    "tech_blue": {
        "name": "Tech Blue",
        "font": "Segoe UI",
        "bg": RGBColor(240, 245, 255),          # Alice Blue
        "title": RGBColor(21, 101, 192),        # Tech Blue
        "bullet": RGBColor(55, 71, 79),         # Blue Gray
        "accent": RGBColor(33, 150, 243),       # Light Blue
    },
    "medical_white": {
        "name": "Medical White",
        "font": "Calibri",
        "bg": RGBColor(255, 255, 255),          # White
        "title": RGBColor(21, 87, 153),         # Medical Blue
        "bullet": RGBColor(70, 70, 70),         # Dark Gray
        "accent": RGBColor(38, 166, 154),       # Teal
    },
    "academic_blue": {
        "name": "Academic Blue",
        "font": "Times New Roman",
        "bg": RGBColor(250, 250, 255),          # Ghost White
        "title": RGBColor(13, 71, 161),         # Navy Blue
        "bullet": RGBColor(60, 60, 60),         # Charcoal
        "accent": RGBColor(66, 133, 244),       # Blue
    },
}


def build_powerpoint(
    slides: List[Dict[str, Any]],
    theme_name: str = "professional",
    title_font_size: int = 32,
    bullet_font_size: int = 18
) -> str:
    """
    🎨 PowerPoint Presentation banata hai
    
    Kaise kaam karta hai:
    1. Empty presentation banata hai
    2. Theme apply karta hai
    3. Har slide ko add karta hai
    4. File save karta hai
    
    Args:
        slides: List of slide dictionaries (AI se aaye hue)
        theme_name: Konsa theme use karna hai
        title_font_size: Title ka font size
        bullet_font_size: Bullets ka font size
    
    Returns:
        File path jahan presentation save hui
    """
    
    # Step 1: Theme get karna
    if theme_name not in THEMES:
        logger.warning(f"Theme '{theme_name}' not found, using 'professional'")
        theme_name = "professional"
    
    theme = THEMES[theme_name]
    logger.info(f"🎨 Using theme: {theme['name']}")
    
    # Step 2: Presentation object banana
    prs = Presentation()
    prs.slide_width = Inches(10)   # Standard width
    prs.slide_height = Inches(7.5) # Standard height
    
    # Step 3: Har slide ko add karna
    for idx, slide_data in enumerate(slides, 1):
        logger.info(f"📄 Creating slide {idx}: {slide_data.get('title', 'Untitled')}")
        add_slide(prs, slide_data, theme, title_font_size, bullet_font_size)
    
    # Step 4: File save karna
    os.makedirs("static", exist_ok=True)
    filename = f"presentation_{uuid.uuid4().hex[:8]}.pptx"
    filepath = os.path.join("static", filename)
    
    prs.save(filepath)
    logger.info(f"💾 Saved: {filepath}")
    
    return filepath


def add_slide(
    prs: Presentation,
    slide_data: Dict[str, Any],
    theme: Dict,
    title_size: int,
    bullet_size: int
):
    """
    Ek slide ko presentation mein add karta hai
    
    Slide Structure:
    - Title at top
    - Bullets in the middle
    - Clean aur professional look
    """
    
    # Blank slide layout (custom design ke liye)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    
    # Background color set karna
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = theme["bg"]
    
    # Title add karna
    title_text = slide_data.get("title", "Slide Title")
    title_box = slide.shapes.add_textbox(
        Inches(0.5),    # Left position
        Inches(0.5),    # Top position
        Inches(9),      # Width
        Inches(1)       # Height
    )
    
    title_frame = title_box.text_frame
    title_frame.text = title_text
    title_frame.word_wrap = True
    
    # Title formatting
    title_para = title_frame.paragraphs[0]
    title_para.font.name = theme["font"]
    title_para.font.size = Pt(title_size)
    title_para.font.bold = True
    title_para.font.color.rgb = theme["title"]
    
    # Content (bullets) add karna
    content = slide_data.get("content", [])
    
    if content:
        content_box = slide.shapes.add_textbox(
            Inches(0.7),    # Left (with small indent)
            Inches(2),      # Top (below title)
            Inches(8.6),    # Width
            Inches(4.5)     # Height
        )
        
        text_frame = content_box.text_frame
        text_frame.word_wrap = True
        
        # Har bullet point add karna
        for i, item in enumerate(content):
            bullet_text = item.get("text", "")
            
            if i == 0:
                # First paragraph already exists
                para = text_frame.paragraphs[0]
            else:
                # Add new paragraph
                para = text_frame.add_paragraph()
            
            para.text = bullet_text
            para.level = 0  # Main bullet point
            
            # Bullet formatting
            para.font.name = theme["font"]
            para.font.size = Pt(bullet_size)
            para.font.color.rgb = theme["bullet"]
            para.space_after = Pt(10)  # Space between bullets
            
            # Bullet style
            para.bullet = True
    
    # Accent line at bottom (optional decoration)
    accent_line = slide.shapes.add_shape(
        1,  # Line shape
        Inches(0.5),
        Inches(6.8),
        Inches(9),
        Inches(0.05)
    )
    accent_line.fill.solid()
    accent_line.fill.fore_color.rgb = theme["accent"]
    accent_line.line.fill.background()


# ============ Testing (agar directly run karo to) ============
if __name__ == "__main__":
    # Sample slides data
    test_slides = [
        {
            "title": "Welcome to Our Presentation",
            "content": [
                {"type": "bullet", "text": "This is a test presentation"},
                {"type": "bullet", "text": "Created with Python and python-pptx"},
                {"type": "bullet", "text": "Simple and clean code"},
            ]
        },
        {
            "title": "Key Features",
            "content": [
                {"type": "bullet", "text": "Easy to understand"},
                {"type": "bullet", "text": "Clean code structure"},
                {"type": "bullet", "text": "Multiple themes available"},
                {"type": "bullet", "text": "Professional looking slides"},
            ]
        }
    ]
    
    # Test all themes
    for theme_name in THEMES.keys():
        print(f"\n🎨 Testing theme: {theme_name}")
        filepath = build_powerpoint(test_slides, theme_name)
        print(f"✅ Created: {filepath}")