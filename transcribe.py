#!/usr/bin/env python3
"""
Simple Audio-to-Text Transcription Tool
Uses the SpeechRecognition library (with optional pydub support for MP3/M4A/OGG).
"""

import argparse
import os
import sys
import tempfile
import speech_recognition as sr

NATIVE_FORMATS = {".wav", ".aiff", ".aif", ".flac"}


def convert_to_wav(audio_path: str) -> str:
    """Convert non-WAV audio files (MP3, M4A, OGG, etc.) to a temporary WAV file."""
    try:
        from pydub import AudioSegment
    except ImportError as exc:
        raise RuntimeError(
            "Converting non-WAV files requires 'pydub' and FFmpeg. "
            "Install pydub with: pip install pydub"
        ) from exc

    audio = AudioSegment.from_file(audio_path)
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp.close()
    audio.export(tmp.name, format="wav")
    return tmp.name


def transcribe_audio(audio_path: str, language: str = "en-US") -> str:
    """Transcribe an audio file to text using Google's free Web Speech API."""
    if not os.path.isfile(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    ext = os.path.splitext(audio_path)[1].lower()
    temp_wav = None
    target_path = audio_path

    if ext not in NATIVE_FORMATS:
        print(f"Converting '{ext}' to WAV...")
        temp_wav = convert_to_wav(audio_path)
        target_path = temp_wav

    recognizer = sr.Recognizer()

    try:
        with sr.AudioFile(target_path) as source:
            print("Reading audio...")
            audio_data = recognizer.record(source)

        print("Transcribing...")
        return recognizer.recognize_google(audio_data, language=language)
    except sr.UnknownValueError as exc:
        raise ValueError("Could not understand the audio.") from exc
    except sr.RequestError as exc:
        raise ConnectionError(f"Speech recognition service error: {exc}") from exc
    finally:
        if temp_wav and os.path.exists(temp_wav):
            os.remove(temp_wav)


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert an audio recording into text.")
    parser.add_argument(
        "audio_file",
        nargs="?",
        help="Path to the audio file (WAV, FLAC, AIFF, or MP3/M4A/OGG with pydub).",
    )
    parser.add_argument(
        "-l", "--language",
        default="en-US",
        help="Language code for recognition (default: en-US, e.g., hi-IN, es-ES).",
    )
    parser.add_argument(
        "-o", "--output",
        help="Optional path to save the transcribed text as a .txt file.",
    )
    args = parser.parse_args()

    audio_path = args.audio_file or input("Enter the path to your audio file: ").strip().strip('"')

    try:
        transcript = transcribe_audio(audio_path, language=args.language)
    except Exception as err:
        print(f"Error: {err}", file=sys.stderr)
        sys.exit(1)

    print("\n--- Transcription ---")
    print(transcript)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(transcript + "\n")
        print(f"\nSaved transcript to: {args.output}")


if __name__ == "__main__":
    main()
