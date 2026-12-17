import sys

from app.audio.tts import speak


def main():

    if len(sys.argv) < 2:
        return

    text = sys.argv[1]

    speak(text)


if __name__ == "__main__":
    main()