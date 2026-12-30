import datetime
import time
import urllib.parse
import webbrowser
import pyautogui
import pyttsx3
import speech_recognition as sr
from thefuzz import fuzz, process

engine = pyttsx3.init()

CONFIDENCE_THRESHOLD = 75
COMMANDS = {
    "what time is it": "time",
    "tell me the time": "time",
    "time": "time",
    "take a screenshot": "screenshot",
    "screenshot": "screenshot",
    "volume up": "volume_up",
    "turn up the volume": "volume_up",
    "volume down": "volume_down",
    "turn down the volume": "volume_down",
    "mute": "mute",
    "unmute": "mute",
    "pause": "play_pause",
    "play": "play_pause",
    "resume": "play_pause",
    "next track": "next_track",
    "skip song": "next_track",
    "minimize all": "minimize",
    "show desktop": "minimize",
    "exit": "exit",
    "quit": "exit",
    "stop": "exit",
}


def speak(text: str):
    engine.say(text)
    engine.runAndWait()


def listen() -> str:
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("\nListening...")
        audio = recognizer.listen(source)

    try:
        command = recognizer.recognize_google(audio)
        command = command.lower()
        print(f"You said: {command}")
        return command

    except Exception:
        speak("Sorry, I didn't understand")
        return ""


def get_action(spokentext: str):
    best_match, score = process.extractOne(spokentext, list(COMMANDS.keys()))
    print(f"Best Match: {best_match}, Confidence: {score}%")

    if score >= CONFIDENCE_THRESHOLD:
        return COMMANDS[best_match]
    return None


def open_website(site_name: str):
    for filler in ["the ", "website ", "site "]:
        if site_name.startswith(filler):
            site_name = site_name[len(filler):]

    site = site_name.replace(" ", "").strip()

    if "." not in site:
        site = f"{site}.com"

    url = f"https://{site}"
    speak(f"Opening {site}")
    print(f"Opening {url}")
    webbrowser.open(url)
    time.sleep(1)


def search_web(query: str, platform: str = "google"):
    encoded_query = urllib.parse.quote_plus(query)

    if platform == "youtube":
        url = f"https://youtube.com{encoded_query}"
        speak(f"Searching YouTube for {query}")
    else:
        url = f"https://google.com{encoded_query}"
        speak(f"Searching Google for {query}")

    print(f"Opening {url}")
    webbrowser.open(url)
    time.sleep(1)


def run_desktop_action(action: str):
    if action == "screenshot":
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}.png"
        pyautogui.screenshot(filename)
        speak("Screenshot saved.")
        print(f"Saved {filename}")

    elif action == "volume_up":
        # Press volumeup 5 times so the change is noticeable (10% jump on Windows)
        pyautogui.press("volumeup", presses=5)
        speak("Volume up")

    elif action == "volume_down":
        pyautogui.press("volumedown", presses=5)
        speak("Volume down")

    elif action == "mute":
        pyautogui.press("volumemute")

    elif action == "play_pause":
        pyautogui.press("playpause")

    elif action == "next_track":
        pyautogui.press("nexttrack")
        speak("Skipped")

    elif action == "minimize":
        pyautogui.hotkey("win", "d")
        speak("Showing desktop")


if __name__ == "__main__":
    speak("Voice Assistant is Ready")
    print("Voice Assistant is Ready")

    while True:
        command = listen()

        if command != "":
            words = command.split(" ", 1)
            first_word = words[0]

            if len(words) > 1 and fuzz.ratio(first_word, "open") >= 75:
                open_website(words[1])

            elif len(words) > 1 and (fuzz.ratio(first_word, "search") >= 75 or fuzz.ratio(first_word, "google") >= 75):
                query = words[1][4:] if words[1].startswith("for ") else words[1]
                search_web(query, "google")

            elif len(words) > 1 and (fuzz.ratio(first_word, "youtube") >= 75 or fuzz.ratio(first_word, "play") >= 75):
                search_web(words[1], "youtube")

            else:
                action = get_action(command)

                if action == "time":
                    currenttime = datetime.datetime.now().strftime("%I:%M %p")
                    speak(f"The current time is {currenttime}")
                    print(f"The current time is {currenttime}")

                elif action in ["screenshot", "volume_up", "volume_down", "mute", "play_pause", "next_track", "minimize"]:
                    run_desktop_action(action)

                elif action == "exit":
                    speak("Good Bye!")
                    print("Exiting Voice Assistant")
                    break

                else:
                    speak("Command not recognized.")
