from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from backend.database.database import create_db_and_tables, get_session
from sqlmodel import Session, select
from backend.database.models import Screenshot
from backend.watcher import ScreenshotWatcher
from typing import List
import os

app = FastAPI(title="Screenshot Intelligence API")

# Global watcher instance
watcher = None

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"], # Vite default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/images", StaticFiles(directory="."), name="images")

@app.on_event("startup")
def on_startup():
    create_db_and_tables()
    
    # Start Watcher
    global watcher
    watch_dir = os.path.join(os.getcwd(), "test_screenshots")
    watcher = ScreenshotWatcher(watch_dir)
    watcher.start()

@app.on_event("shutdown")
def on_shutdown():
    global watcher
    if watcher:
        watcher.stop()

@app.get("/api/screenshots", response_model=List[Screenshot])
def get_screenshots(session: Session = Depends(get_session)):
    screenshots = session.exec(select(Screenshot).order_by(Screenshot.created_at.desc())).all()
    return screenshots

from fastapi import UploadFile, File
import shutil

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    file_location = os.path.join("test_screenshots", file.filename)
    with open(file_location, "wb+") as file_object:
        shutil.copyfileobj(file.file, file_object)
    
    # storage of the file will trigger the watcher automatically
    return {"info": f"file '{file.filename}' saved at '{file_location}'"}

from fastapi import HTTPException
from backend.database.vector_store import vector_store

@app.delete("/api/screenshots/{screenshot_id}")
def delete_screenshot(screenshot_id: int, session: Session = Depends(get_session)):
    screenshot = session.get(Screenshot, screenshot_id)
    if not screenshot:
        raise HTTPException(status_code=404, detail="Screenshot not found")
    
    # 1. Delete file from disk
    try:
        if os.path.exists(screenshot.file_path):
            os.remove(screenshot.file_path)
    except Exception as e:
        print(f"Error deleting file: {e}")

    # 2. Delete from Vector Store
    vector_store.delete_screenshot(str(screenshot_id))

    # 3. Delete from DB
    session.delete(screenshot)
    session.commit()
    
    return {"ok": True}
