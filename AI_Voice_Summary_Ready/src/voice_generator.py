# src/voice_generator.py
import os
from config import keys

def text_to_speech(text, out_path=None):
    if out_path is None:
        out_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'summary.mp3')
    if keys.ELEVENLABS_API_KEY and not keys.ELEVENLABS_API_KEY.startswith('your-'):
        try:
            import requests
            url = 'https://api.elevenlabs.io/v1/text-to-speech/21m00Tcm4TlvDq8ikWAM'
            headers = {'xi-api-key': keys.ELEVENLABS_API_KEY, 'Content-Type':'application/json'}
            payload = {'text': text, 'model_id': 'eleven_monolingual_v1'}
            resp = requests.post(url, json=payload, headers=headers, timeout=30)
            if resp.status_code == 200:
                with open(out_path, 'wb') as f:
                    f.write(resp.content)
                return True, out_path
            else:
                return False, f'ElevenLabs error: {resp.status_code} {resp.text}'
        except Exception as e:
            return False, str(e)
    # fallback to gTTS
    try:
        from gtts import gTTS
        tts = gTTS(text)
        tts.save(out_path)
        return True, out_path
    except Exception as e:
        return False, str(e)
