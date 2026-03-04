import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

class SpeechToText:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key or self.api_key == "tvuj-api-klic-zde":
            raise ValueError("Byl zastižen chybějící nebo výchozí GROQ_API_KEY v .env souboru. Zadejte platný klíč.")
        self.client = Groq(api_key=self.api_key)
        # Using whisper-large-v3 model on Groq
        self.model = "whisper-large-v3-turbo" # The turbo variant is extremely fast

    def transcribe(self, audio_filepath):
        """Odešle audio soubor ke zpracování přes Groq Whisper a vrátí text."""
        print("⏳ Přepisuji audio...")
        try:
            with open(audio_filepath, "rb") as file:
                transcription = self.client.audio.transcriptions.create(
                    file=(audio_filepath, file.read()),
                    model=self.model,
                    language="cs", # Nucený jazyk na češtinu zrychluje a zpřesňuje přepis
                    response_format="json",
                )
            text = transcription.text
            print(f"👂 Uživatel: {text}")
            return text
        except Exception as e:
            print(f"❌ Chyba při STT transkripci: {e}")
            return ""

if __name__ == "__main__":
    # Test script if called manually
    try:
        stt = SpeechToText()
        # You would pass a real file path here for testing
        # text = stt.transcribe("temp.wav")
        print("Třída SpeechToText úspěšně inicializována.")
    except Exception as e:
        print(f"Error: {e}")
