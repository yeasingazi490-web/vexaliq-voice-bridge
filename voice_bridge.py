
import os
import json
import subprocess
import urllib.request
import urllib.error

MODEL = "gemini-2.5-flash"
API_KEY = os.getenv("GEMINI_API_KEY")

def speak(text):
    print("VEXALIQ:", text)
    subprocess.run(
        ["termux-tts-speak", "-l", "bn", text],
        check=False
    )

def listen():
    print("\nশুনছি... কথা বলুন।")
    result = subprocess.run(
        ["termux-speech-to-text"],
        capture_output=True,
        text=True,
        timeout=90
    )
    return result.stdout.strip()

def ask_gemini(message):
    if not API_KEY:
        return "Gemini API Key পাওয়া যায়নি।"

    url = (
        "https://generativelanguage.googleapis.com/"
        f"v1beta/models/{MODEL}:generateContent"
    )

    payload = {
        "system_instruction": {
            "parts": [{
                "text": "তুমি VEXALIQ AI OS। "
                        "তুমি একজন বাংলা ভাষাভিত্তিক "
                        "ব্যক্তিগত AI সহকারী। সবসময় সহজ "
                        "বাংলায় উত্তর দেবে।"
            }]
        },
        "contents": [{
            "parts": [{"text": message}]
        }]
    }

    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": API_KEY
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))

        return data["candidates"][0]["content"]["parts"][0]["text"]

    except Exception as error:
        return f"সংযোগে সমস্যা হয়েছে: {error}"

def main():
    speak("স্বাগতম! VEXALIQ Voice Bridge চালু হয়েছে।")

    while True:
        try:
            command = listen()

            if not command:
                speak("আপনার কথা বুঝতে পারিনি। আবার বলুন।")
                continue

            print("আপনি:", command)

            if command.lower() in ["exit", "quit", "বন্ধ করো"]:
                speak("বিদায়! VEXALIQ বন্ধ হচ্ছে।")
                break

            answer = ask_gemini(command)
            speak(answer)

        except KeyboardInterrupt:
            speak("VEXALIQ বন্ধ হচ্ছে।")
            break

        except Exception as error:
            print("ERROR:", error)
            speak("একটি সমস্যা হয়েছে। আবার চেষ্টা করুন।")

if __name__ == "__main__":
    main()
