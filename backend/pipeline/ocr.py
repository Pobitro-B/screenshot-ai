import pytesseract
from PIL import Image
import logging
import os

logger = logging.getLogger(__name__)

# Common Tesseract paths on Windows
TESSERACT_CMD_PATHS = [
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    r"C:\Users\Pobitro Bhattacharya\AppData\Local\Tesseract-OCR\tesseract.exe"
]

def setup_tesseract():
    # Check if tesseract is in PATH first
    try:
        version = pytesseract.get_tesseract_version()
        logger.info(f"Tesseract found in PATH. Version: {version}")
        return True
    except:
        pass

    for path in TESSERACT_CMD_PATHS:
        if os.path.exists(path):
            pytesseract.pytesseract.tesseract_cmd = path
            logger.info(f"Tesseract found at: {path}")
            return True
            
    logger.error("CRITICAL: Tesseract executable not found. OCR will not work.")
    return False

setup_tesseract()

def extract_text(image_path: str) -> str:
    """
    Extracts text from an image using Tesseract OCR.
    """
    if not os.path.exists(image_path):
        logger.error(f"Image not found for OCR: {image_path}")
        return ""

    try:
        image = Image.open(image_path)
        # Verify image validity
        image.verify()
        # Reopen after verify
        image = Image.open(image_path)
        
        text = pytesseract.image_to_string(image)
        if not text.strip():
            logger.warning(f"OCR returned empty text for {image_path}. Image might be too blurry or contain no text.")
        else:
            logger.info(f"OCR Success for {image_path}: {text[:50]}...")
            
        return text.strip()
    except Exception as e:
        logger.error(f"Error extracting text from {image_path}: {e}")
        return ""
