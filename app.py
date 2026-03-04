from flask import Flask, render_template, jsonify, send_file
import sys
import os
import threading

# Import the existing jeeves modules
from stt_groq import SpeechToText
from brain import Brain
from tts_edge import TextToSpeech

app = Flask(__name__)

# Single instance of Jeeves components
stt = SpeechToText()
brain = Brain()
tts = TextToSpeech()

# State object to let the frontend know what phase we're in
state = {"status": "idle"}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/state')
def get_state():
    return jsonify({"state": state["status"]})

@app.route('/api/audio')
def serve_audio():
    """Vrátí vygenerovaný MP3 soubor pro přehrání v prohlížeči."""
    audio_path = os.path.join(os.path.dirname(__file__), "response.mp3")
    if os.path.exists(audio_path):
        return send_file(audio_path, mimetype="audio/mpeg")
    return jsonify({"error": "Audio not found"}), 404

@app.route('/api/transact', methods=['POST'])
def transact():
    global state
    try:
        # Phase 1: RECORDING
        state["status"] = "listening"
        audio_file = record_fixed_duration()
        
        if not audio_file:
             state["status"] = "idle"
             return jsonify({"status": "error", "message": "Nahrávání selhalo."})
             
        # Phase 2: STT + Brain (Thinking)
        state["status"] = "thinking"
        transcript = stt.transcribe(audio_file)
        
        if not transcript or len(transcript.strip()) == 0:
            state["status"] = "idle"
            return jsonify({"status": "error", "message": "Nebylo detekováno žádné slovo."})
            
        # Brain Processing
        answer = brain.process_query(transcript)
        
        # Phase 3: TTS - Generate MP3 (browser will play it)
        has_audio = False
        if answer:
            state["status"] = "speaking"
            result = tts.generate_only(answer, "response.mp3")
            has_audio = result is not None
        
        state["status"] = "idle"
        return jsonify({
            "status": "success",
            "transcript": transcript,
            "response": answer if answer else "Jeeves nevymyslel odpověď.",
            "has_audio": has_audio
        })
        
    except Exception as e:
        state["status"] = "idle"
        return jsonify({"status": "error", "message": str(e)})

def record_fixed_duration(filename="user_input_web.wav", duration=5):
    """Pomocná funkce: nahrává natvrdo 5 vteřin od stisku tlačítka v GUI."""
    import sounddevice as sd
    import soundfile as sf
    print(f"🎤 Nahrávám přes web po dobu {duration} sekund...")
    try:
        samplerate = 16000
        channels = 1
        myrecording = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=channels)
        sd.wait()
        sf.write(filename, myrecording, samplerate, subtype='PCM_16')
        print(f"✅ Záznam webový uložen do {filename}")
        return filename
    except Exception as e:
         print(e)
         return None

if __name__ == '__main__':
    print("🚀 Spouštím Jeeves Web UI na http://127.0.0.1:5000")
    app.run(debug=True, use_reloader=False)
