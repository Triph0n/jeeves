import sounddevice as sd
import soundfile as sf
import queue
import sys

class AudioRecorder:
    def __init__(self, samplerate=16000, channels=1):
        self.samplerate = samplerate
        self.channels = channels
        self.q = queue.Queue()
        self.recording = False

    def callback(self, indata, frames, time, status):
        """This is called for each audio block by sounddevice."""
        if status:
            print(status, file=sys.stderr)
        self.q.put(indata.copy())

    def record_until_keypress(self, filename="temp.wav"):
        """Records audio until the user presses Enter."""
        self.q = queue.Queue()  # Reset queue
        print("\n🎤 Nahrávám... (Stiskněte Enter pro ukončení nahrávání)")
        
        try:
            # Make sure we use default input device
            with sf.SoundFile(filename, mode='w', samplerate=self.samplerate,
                              channels=self.channels, subtype='PCM_16') as file:
                with sd.InputStream(samplerate=self.samplerate, channels=self.channels,
                                    callback=self.callback):
                    # Record while waiting for user input
                    input()
                    
                    # User pressed Enter, stop collecting data from queue and write to file
                    while not self.q.empty():
                        file.write(self.q.get())
            
            print(f"✅ Záznam uložen do {filename}")
            return filename
            
        except Exception as e:
            print(f"❌ Chyba při nahrávání: {e}")
            return None

if __name__ == "__main__":
    # Test recording
    print("Stiskněte Enter pro zahájení testovacího nahrávání...")
    input()
    recorder = AudioRecorder()
    recorder.record_until_keypress()
