import asyncio
import edge_tts
import os

class TextToSpeech:
    def __init__(self, voice="cs-CZ-AntoninNeural"):
        self.voice = voice

    async def _generate_audio(self, text, output_file="response.mp3"):
        communicate = edge_tts.Communicate(text, self.voice)
        await communicate.save(output_file)

    def speak(self, text):
        """Vygeneruje audio ze zadaného textu a přehraje ho."""
        if not text or len(text.strip()) == 0:
            return
            
        print("🔊 Mluvím...")
        output_file = "response.mp3"
        
        # Spuštění asynchronní generace v synchronní metodě
        asyncio.run(self._generate_audio(text, output_file))
        
        # Přehrání zvuku na Windows
        self._play_audio_windows(output_file)

    def generate_only(self, text, output_file="response.mp3"):
        """Vygeneruje MP3 soubor bez přehrávání (pro webové rozhraní)."""
        if not text or len(text.strip()) == 0:
            return None
        print("🔊 Generuji audio...")
        asyncio.run(self._generate_audio(text, output_file))
        return output_file

    def _play_audio_windows(self, filepath):
        """Přehrávání vygenerovaného .mp3 souboru na Windows (skrytě na pozadí)."""
        try:
            import subprocess
            abs_path = os.path.abspath(filepath).replace("'", "''")
            file_size = os.path.getsize(filepath)
            estimated_duration = max(1, int(file_size / 3500))
            
            ps_script = (
                "Add-Type -AssemblyName presentationCore; "
                "$p = New-Object System.Windows.Media.MediaPlayer; "
                f"$p.Open('{abs_path}'); "
                "Start-Sleep -Milliseconds 300; "
                "$p.Play(); "
                f"Start-Sleep -Seconds {estimated_duration}; "
                "$p.Close()"
            )
            proc = subprocess.Popen(
                ["powershell", "-WindowStyle", "Hidden", "-Command", ps_script],
                creationflags=0x08000000
            )
            proc.wait()  # Počká přesně do konce přehrávání, žádná needless extra pauza
        except Exception as e:
            print(f"❌ Nelze přehrát zvukový soubor: {e}")

if __name__ == "__main__":
    # Test script
    tts = TextToSpeech()
    # tts.speak("Dobrý den pane, jak vám mohu pomoci?")
    print("Třída TextToSpeech inicializována.")
