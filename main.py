import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from stt_service import recognize
from pydantic import BaseModel
from fastapi import Response, HTTPException
# Импортируем нашу НОВУЮ REST v3 функцию
from tts_service import synthesize_speech_rest_v3

app = FastAPI()


async def audio_stream_generator(websocket: WebSocket):
    """
    Асинхронный генератор, который читает аудио-байты из WebSocket
    и передает их дальше.
    """
    try:
        while True:
            audio_chunk = await websocket.receive_bytes()
            yield audio_chunk
    except WebSocketDisconnect:
        print("Генератор: клиент отключился, завершаем поток.")
        return


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("Клиент подключился.")

    # Создаем генератор аудиопотока из WebSocket
    audio_generator = audio_stream_generator(websocket)

    try:
        # Запускаем распознавание и итерируемся по результатам
        async for result in recognize(audio_generator):
            # Отправляем результат обратно клиенту
            await websocket.send_json(result)

    except WebSocketDisconnect:
        print("Основной цикл: клиент отключился.")
    except Exception as e:
        print(f"Произошла ошибка: {e}")
    finally:
        print("Завершение сессии.")


class TextToSynthesize(BaseModel):
    text: str


@app.post("/synthesize")
async def synthesize_endpoint(data: TextToSynthesize):
    if not data.text:
        raise HTTPException(status_code=400, detail="Текст не может быть пустым.")

    # Вызываем НОВУЮ REST v3 функцию
    audio_content = synthesize_speech_rest_v3(data.text)

    if audio_content:
        # Возвращаем аудиофайл с правильным MIME-типом для WAV
        return Response(content=audio_content, media_type="audio/wav")
    else:
        raise HTTPException(status_code=500, detail="Не удалось синтезировать речь.")