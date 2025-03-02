Automated Transcription System

Overview

This project is an automated transcription system using OpenAI's Whisper model. It continuously monitors a specified directory for new audio/video files and transcribes them into text format. The system supports multiple output formats, translation, and archives processed files.

Features

Automatically transcribes audio and video files placed in a monitored directory.

Supports multiple formats: .mp3, .wav, .mp4, .mkv, .mov, .flv, .aac, .m4a.

Outputs transcriptions in txt, json, or srt format.

Supports translation to other languages.

Logs all transcription activities.

Moves processed files to an archive directory to prevent duplicate processing.

Installation

Ensure you have Python installed, then install the required dependencies:

pip install -U openai-whisper ffmpeg-python openai watchdog

Configuration

Modify the following parameters in the script if necessary:

WATCH_DIR: Directory to monitor for new files.

PROCESSED_FILES_TRACKER: Tracks already processed files.

LOG_FILE: Stores logs of transcriptions.

ARCHIVE_DIR: Directory to store processed files.

SUPPORTED_FORMATS: File formats supported for transcription.

OUTPUT_FORMATS: Available output formats (txt, json, srt).

Usage

Run the script:

python transcription_system.py

The system will:

Scan the WATCH_DIR for existing supported files and process them.

Monitor the directory for new files and transcribe them.

Save the transcription in the specified format.

Move processed files to the archive directory.

Transcription Output

The transcribed text is saved in the WATCH_DIR with the same base filename but with the chosen output format extension (e.g., audio.txt).

Translation Support

To translate transcriptions to another language, modify the translate_to parameter in transcribe_file().

Logging

All events and errors are logged in transcription_log.txt.

Stopping the System

Press CTRL+C to stop the script.

Notes

Ensure ffmpeg is installed for handling various media formats.

The system uses Whisper's medium model by default, but you can change it to small, large, etc.

License

This project is open-source and can be modified for personal or commercial use.

