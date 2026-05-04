import os
from gtts import gTTS

def generate_audio(text, lang='en'):
    """Generate TTS audio and save to temp file."""
    try:
        # Check if hindi
        tts_lang = 'hi' if lang == 'hi' else 'en'
        tts = gTTS(text=text, lang=tts_lang, slow=False)
        
        # Save to temp directory
        temp_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "temp_assets")
        os.makedirs(temp_dir, exist_ok=True)
        
        import time
        ts = int(time.time())
        file_path = os.path.join(temp_dir, f"alert_{ts}.mp3")
        tts.save(file_path)
        return file_path
    except Exception as e:
        print(f"TTS Error: {e}")
        return None
