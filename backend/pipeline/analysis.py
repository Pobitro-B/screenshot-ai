import logging
from backend.pipeline.ocr import extract_text
from backend.pipeline.classifier import classifier

logger = logging.getLogger(__name__)

def analyze_screenshot(image_path: str):
    """
    Orchestrates the analysis pipeline:
    1. OCR
    2. Classification
    """
    logger.info(f"Starting analysis for {image_path}")
    
    # 1. OCR
    extracted_text = extract_text(image_path)
    logger.info(f"Extracted text length: {len(extracted_text)}")
    
    # 2. Classification
    categories = classifier.classify(extracted_text, image_path=image_path)
    
    # 2. Return data structure
    return {
        "text": extracted_text,
        "categories": categories
    }
