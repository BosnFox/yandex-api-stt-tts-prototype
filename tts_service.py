import os
import base64
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("YC_API_KEY")

# --- НОВЫЙ URL для REST API v3 ---
TTS_URL = "https://tts.api.cloud.yandex.net/tts/v3/utteranceSynthesis"

# --- Настройки голоса ---
VOICE = "alena"
EMOTION = "good"
SPEED = "1.0"


# ------------------------


def synthesize_speech_rest_v3(text_to_synthesize: str) -> bytes | None:
    """
    Отправляет текст в Yandex SpeechKit TTS REST API v3 и возвращает
    аудио-контент. В случае ошибки возвращает None.
    """
    print(f"Синтезирую речь для текста: '{text_to_synthesize}' через REST v3")

    headers = {
        "Authorization": f"Api-Key {API_KEY}"
    }

    # Тело запроса теперь в формате JSON
    data = {
        "text": text_to_synthesize,
        "hints": [
            {"voice": VOICE},
            {"speed": SPEED}
        ],
        # Указываем, что хотим получить аудио в формате WAV
        "outputAudioSpec": {
            "containerAudio": {
                "containerAudioType": "WAV"
            }
        }
    }

    try:
        response = requests.post(TTS_URL, headers=headers, json=data)

        if response.status_code == 200:
            response_json = response.json()
            # Декодируем аудио из Base64
            audio_content = base64.b64decode(response_json['result']['audioChunk']['data'])
            print("Синтез успешен.")
            return audio_content
        else:
            print(f"Ошибка синтеза: {response.status_code} - {response.text}")
            return None

    except Exception as e:
        print(f"Исключение при запросе к TTS API: {e}")
        return None