
import sounddevice as sd
import speech_recognition as sr
import numpy as np
import webbrowser
import urllib.parse
import subprocess
import os
import winsound

# Microphone settings
MIC = 15
SAMPLE_RATE = 48000

recognizer = sr.Recognizer()

active = False

def listen(seconds):
    """Record audio and convert it to text using Google."""
    audio = sd.rec(
        int(seconds * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        device=MIC
    )

    sd.wait()

    recorded_audio = sr.AudioData(
        audio.tobytes(),
        SAMPLE_RATE,
        2
    )

    try:
        return recognizer.recognize_google(
            recorded_audio,
            language="en-US"
        ).lower().strip()

    except sr.UnknownValueError:
        return ""

    except sr.RequestError:
        print("Google recognition is unavailable.")
        return ""

def is_wake_phrase(text):
    cleaned = "".join(
        char for char in text
        if char.isalnum() or char.isspace()
    )
    return cleaned.strip() == "jarvis"

def open_chrome(url):
    """Open a URL in Chrome when its usual install path exists."""
    paths = [
        os.path.expandvars(
            r"%PROGRAMFILES%\Google\Chrome\Application\chrome.exe"
        ),
        os.path.expandvars(
            r"%PROGRAMFILES(X86)%\Google\Chrome\Application\chrome.exe"
        ),
        os.path.expandvars(
            r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"
        )
    ]

    for path in paths:
        if os.path.exists(path):
            subprocess.Popen([path, url])
            return

    webbrowser.open(url)

def handle_command(text):
    print("Command:", text)

    if text.startswith("open "):
        site = text[5:].strip()

        websites = {
            "youtube": "https://www.youtube.com",
            "google": "https://www.google.com",
            "reddit": "https://www.reddit.com",
            "spotify": "https://open.spotify.com"
        }

        if site in websites:
            open_chrome(websites[site])
        else:
            print("I don't recognize that website.")
        return

    if text.startswith("search youtube for "):
        query = text.replace("search youtube for ", "", 1)
        url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(query)
        open_chrome(url)
        return

    if text.startswith("search google for "):
        query = text.replace("search google for ", "", 1)
    elif text.startswith("search for "):
        query = text.replace("search for ", "", 1)
    else:
        query = text

    url = "https://www.google.com/search?q=" + urllib.parse.quote_plus(query)
    open_chrome(url)

print("================================")
print("       JARVIS ASSISTANT")
print("================================")
print("Standby. Say Jarvis to activate.")
print("Press Ctrl+C to exit.")
print()

try:
    while True:

        if not active:
            text = listen(2)

            if is_wake_phrase(text):
                active = True
                print("\nJarvis activated. Listening for commands.")
                winsound.Beep(1000, 200)

        else:
            text = listen(4)

            if not text:
                continue

            if is_wake_phrase(text):
                active = False
                print("\nJarvis deactivated. Back to standby.")
                winsound.Beep(600, 200)
                continue

            handle_command(text)

except KeyboardInterrupt:
    print("\nJarvis shutting down.")
