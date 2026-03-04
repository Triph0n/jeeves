import os
import sys
import time
import sounddevice as sd
import soundfile as sf

from stt_groq import SpeechToText
from brain import Brain
from tts_edge import TextToSpeech

GOODBYE_PHRASES = ["můžete jít", "muzete jit", "můžeš jít", "muzes jit", "sbohem", "konec", "vypni se"]
RECORD_DURATION = 5  # sekund nahrávání

def record_audio(filename="user_input.wav", duration=RECORD_DURATION, samplerate=16000):
    """Nahraje audio z mikrofonu po stanovenou dobu."""
    print(f"\n🎤 Naslouchám ({duration}s)...")
    try:
        recording = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1)
        sd.wait()
        sf.write(filename, recording, samplerate, subtype='PCM_16')
        return filename
    except Exception as e:
        print(f"❌ Chyba nahrávání: {e}")
        return None

def should_exit(transcript):
    """Zkontroluje, zda uživatel řekl klíčovou frázi pro ukončení."""
    text_lower = transcript.lower()
    return any(phrase in text_lower for phrase in GOODBYE_PHRASES)

def main():
    print("=" * 50)
    print("  J E E V E S  - Sluha a Osobní AI Asistent")
    print("=" * 50)
    
    try:
        print("Zapínám moduly...")
        stt = SpeechToText()
        brain = Brain()
        tts = TextToSpeech()
        print("✅ Moduly připraveny.")
        tts.speak("Dobrý den, pane. Co si budete přát?")
    except Exception as e:
        print(f"❌ Inicializace selhala: {e}")
        sys.exit(1)

    # Hlavní nepřetržitá smyčka
    while True:
        try:
            # Automaticky nahrávej — žádný Enter
            audio_file = record_audio()
            if not audio_file:
                continue
                
            transcript = stt.transcribe(audio_file)
            if not transcript or len(transcript.strip()) == 0:
                continue  # Ticho — poslouchej dál
            
            # Kontrola ukončovací fráze
            if should_exit(transcript):
                print("👋 Rozloučení detekováno.")
                tts.speak("Bylo mi potěšením, pane. Na shledanou.")
                break
            
            # Zpracování dotazu
            answer = brain.process_query(transcript)
            if answer:
                tts.speak(answer)
            # Po domluvení → smyčka pokračuje a hned naslouchá znovu
                
        except KeyboardInterrupt:
            print("\nJeeves byl přerušen. Na shledanou.")
            break
        except Exception as e:
            print(f"❌ Chyba: {e}")

if __name__ == "__main__":
    main()
