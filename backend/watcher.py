import time
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

from backend.processor import process_new_screenshot

class ScreenshotHandler(FileSystemEventHandler):
    def on_created(self, event):
        if not event.is_directory and event.src_path.lower().endswith(('.png', '.jpg', '.jpeg')):
            logger.info(f"New screenshot detected: {event.src_path}")
            process_new_screenshot(event.src_path)

class ScreenshotWatcher:
    def __init__(self, directory_to_watch):
        self.directory = directory_to_watch
        self.observer = Observer()
        self.handler = ScreenshotHandler()

    def start(self):
        if not os.path.exists(self.directory):
            logger.warning(f"Directory {self.directory} does not exist. Creating it.")
            os.makedirs(self.directory)
            
        self.observer.schedule(self.handler, self.directory, recursive=False)
        self.observer.start()
        logger.info(f"Started watching {self.directory}")

    def run_forever(self):
        self.start()
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()

    def stop(self):
        self.observer.stop()
        self.observer.join()
        logger.info("Watcher stopped")

if __name__ == "__main__":
    # Default to a local 'screenshots' folder for testing
    watch_dir = os.path.join(os.getcwd(), "test_screenshots")
    watcher = ScreenshotWatcher(watch_dir)
    watcher.run_forever()
