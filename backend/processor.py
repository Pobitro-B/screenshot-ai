from backend.pipeline.analysis import analyze_screenshot
from backend.database.database import get_session, engine
from backend.database.models import Screenshot
from backend.database.vector_store import vector_store
from sqlmodel import Session, select
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

import time
import os

def wait_for_file(file_path: str, timeout: int = 5):
    """Waits until the file is accessible and has a non-zero size."""
    start_time = time.time()
    while time.time() - start_time < timeout:
        if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
            # Try to open it to ensure it's not locked
            try:
                with open(file_path, 'rb') as f:
                    return True
            except IOError:
                pass
        time.sleep(0.5)
    return False

def process_new_screenshot(file_path: str):
    logger.info(f"Processing: {file_path}")
    
    if not wait_for_file(file_path):
        logger.error(f"File {file_path} is not accessible or empty.")
        return

    with Session(engine) as session:
        # Check if already processed
        statement = select(Screenshot).where(Screenshot.file_path == file_path)
        results = session.exec(statement)
        if results.first():
            logger.info("Screenshot already processed. Skipping.")
            return

        # Create initial DB record
        filename = file_path.split("\\")[-1]
        screenshot = Screenshot(
            filename=filename,
            file_path=file_path,
            created_at=datetime.utcnow(),
            is_processed=False
        )
        session.add(screenshot)
        session.commit()
        session.refresh(screenshot)
        
        try:
            # Run Analysis
            analysis_result = analyze_screenshot(file_path)
            text_content = analysis_result.get("text", "")
            categories = analysis_result.get("categories", ["Uncategorized"])
            
            # Update DB record
            screenshot.ocr_text = text_content
            screenshot.category = categories[0] if categories else "Uncategorized" # Primary category
            screenshot.is_processed = True
            session.add(screenshot)
            session.commit()
            
            # Update Vector DB
            if text_content:
                vector_store.add_screenshot(
                    screenshot_id=str(screenshot.id),
                    text=text_content,
                    metadata={"filename": filename, "category": screenshot.category}
                )
                logger.info("Added to Vector DB")
            
        except Exception as e:
            logger.error(f"Error processing {file_path}: {e}")
            screenshot.processing_error = str(e)
            session.add(screenshot)
            session.commit()
