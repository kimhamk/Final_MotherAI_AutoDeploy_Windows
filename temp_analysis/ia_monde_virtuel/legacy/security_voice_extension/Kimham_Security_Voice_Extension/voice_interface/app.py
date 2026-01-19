
from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import pyttsx3
import threading, queue
# STT placeholders (e.g., use Whisper or other later)
app = Flask(__name__, template_folder='templates', static_folder='static')
socketio = SocketIO(app, cors_allowed_origins='*')

# Simple conversation memory
conversation = []

# TTS engine
tts_engine = pyttsx3.init()
def speak(text):
    tts_engine.say(text)
    tts_engine.runAndWait()

@app.route('/')
def index():
    return render_template('voice_ui.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_input = data.get('message', '')
    conversation.append({'role':'user','text':user_input,'timestamp':__import__('time').time()})
    # Simple echo / placeholder for MotherAI reasoning
    response = f"MotherAI received: {user_input}"
    conversation.append({'role':'assistant','text':response,'timestamp':__import__('time').time()})
    # speak asynchronously
    threading.Thread(target=speak, args=(response,)).start()
    return jsonify({'response':response, 'conversation': conversation})

@socketio.on('voice_message')
def handle_voice(data):
    # Placeholder: receive base64 audio, convert to text by STT (not implemented)
    emit('voice_response', {'text':'Transcription not implemented yet'})

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=7000)
