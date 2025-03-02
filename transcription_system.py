 #!pip install -U openai-whisper
 #!pip install ffmpeg-python
 #!pip install openai
 #!pip install watchdog
import os
import time
import whisper
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import json
from datetime import datetime
import warnings

import utils.transport
import utils.session
warnings.filterwarnings("ignore")

# Configuration
WATCH_DIR = r"/content/"
PROCESSED_FILES_TRACKER = os.path.join(WATCH_DIR, "processed_files.json")
LOG_FILE = os.path.join(WATCH_DIR, "transcription_log.txt")
ARCHIVE_DIR = os.path.join(WATCH_DIR, "archive")
SUPPORTED_FORMATS = (".mp3", ".wav", ".mp4", ".mkv", ".mov", ".flv", ".aac", ".m4a")
OUTPUT_FORMATS = ["txt", "json", "srt"]

# Create necessary directories
os.makedirs(ARCHIVE_DIR, exist_ok=True)

# Load processed files
if os.path.exists(PROCESSED_FILES_TRACKER):
    with open(PROCESSED_FILES_TRACKER, "r") as f:
        processed_files = json.load(f)
else:
    processed_files = {}

def save_processed_files():
    with open(PROCESSED_FILES_TRACKER, "w") as f:
        json.dump(processed_files, f)

def log_message(message: str):
    """Logs messages with timestamps."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as log_file:
        log_file.write(f"[{timestamp}] {message}\n")
    print(message)

def transcribe_file(file_path, language="en", output_format="txt", translate_to=None):
    """Transcribes audio/video files and handles different output formats and translations."""
    if file_path in processed_files:
        log_message(f"Skipping already processed file: {file_path}")
        return

    try:
        log_message(f"Processing file: {file_path}")

        model = whisper.load_model("medium")
        result = model.transcribe(file_path, language=language, verbose=True)

        # Prepare output file paths
        base_name = os.path.splitext(os.path.basename(file_path))[0]
        transcript_path = os.path.join(WATCH_DIR, f"{base_name}.{output_format}")

        # Write the transcript to the specified output format
        if output_format == "txt":
            with open(transcript_path, "w", encoding="utf-8") as f:
                f.write(result['text'])
        elif output_format == "json":
            with open(transcript_path, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=4)
        elif output_format == "srt":
            with open(transcript_path, "w", encoding="utf-8") as f:
                for i, segment in enumerate(result['segments']):
                    f.write(f"{i+1}\n")
                    f.write(f"{segment['start']:.2f} --> {segment['end']:.2f}\n")
                    f.write(f"{segment['text']}\n\n")

        # Translation if needed
        if translate_to:
            log_message(f"Translating to {translate_to}...")
            translated_result = model.transcribe(file_path, task="translate", language=translate_to)
            translated_path = os.path.join(WATCH_DIR, f"{base_name}_translated.txt")
            with open(translated_path, "w", encoding="utf-8") as f:
                f.write(translated_result['text'])
            log_message(f"Translated file saved to: {translated_path}")

        processed_files[file_path] = True
        save_processed_files()
        log_message(f"✅ Transcription saved to: {transcript_path}")

        # Move the processed file to the archive
        archived_path = os.path.join(ARCHIVE_DIR, os.path.basename(file_path))
        os.rename(file_path, archived_path)
        log_message(f"📦 Moved file to archive: {archived_path}")

    except Exception as e:
        log_message(f"❌ Error transcribing {file_path}: {e}")

def scan_directory(directory):
    """Scans the directory for supported files and processes them."""
    for root, _, files in os.walk(directory):
        for file in files:
            if file.lower().endswith(SUPPORTED_FORMATS):
                file_path = os.path.join(root, file)
                transcribe_file(file_path)

class FileHandler(FileSystemEventHandler):
    """Handles file system events."""
    def on_created(self, event):
        if not event.is_directory and event.src_path.lower().endswith(SUPPORTED_FORMATS):
            log_message(f"📂 New file detected: {event.src_path}")
            transcribe_file(event.src_path)

def main():
    """Main function to start the transcription system."""
    log_message(f"🚀 Starting transcription system. Monitoring folder: {WATCH_DIR}")

    # Initial scan to catch existing files
    scan_directory(WATCH_DIR)

    # Start monitoring for new files
    event_handler = FileHandler()
    observer = Observer()
    observer.schedule(event_handler, WATCH_DIR, recursive=True)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        log_message("🛑 Stopping transcription system...")
        observer.stop()

    observer.join()

if __name__ == "__main__":
    main()
