import asyncio

from fastapi import (
    APIRouter,
    WebSocket,
    WebSocketDisconnect,
)

from app.audio.vad import VoiceActivityDetector

from app.audio.audio_buffer import (
    UtteranceBuffer,
    pcm_to_float32,
)

from app.audio.stt import transcribe_array


router = APIRouter()

stt_lock = asyncio.Lock()


@router.websocket("/ws/audio")
async def audio_websocket(
    websocket: WebSocket,
):

    await websocket.accept()

    vad = VoiceActivityDetector()

    buffer = UtteranceBuffer()

    try:

        await websocket.send_json({
            "event": "connected",
            "sample_rate": vad.sample_rate,
            "frame_bytes": vad.frame_bytes,
            "encoding": "pcm_s16le",
        })

        while True:

            frame = await websocket.receive_bytes()

            if len(frame) != vad.frame_bytes:

                await websocket.send_json({
                    "event": "error",
                    "message": "Invalid frame size",
                })

                continue

            speech = vad.is_speech(frame)

            event = buffer.feed(
                frame,
                speech,
            )

            if event is None:
                continue

            await websocket.send_json({
                "event": event.kind,
            })

            if event.kind == "speech_ended":

                audio = pcm_to_float32(
                    event.audio
                )

                async with stt_lock:

                    result = await asyncio.to_thread(
                        transcribe_array,
                        audio,
                    )

                await websocket.send_json({
                    "event": "transcript",
                    **result,
                })

    except WebSocketDisconnect:
        print("Audio client disconnected.")