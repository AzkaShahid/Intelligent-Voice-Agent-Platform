import asyncio
import json

import websockets

from app.audio.live_recorder import LiveRecorder


async def main():

    url = "ws://localhost:8000/ws/audio"

    async with websockets.connect(url) as ws:

        async def receive_events():

            async for message in ws:

                print(
                    json.loads(message)
                )

        async def send_audio():

            with LiveRecorder() as recorder:

                while True:

                    frame = await asyncio.to_thread(
                        recorder.read
                    )

                    if frame is not None:
                        await ws.send(frame)

        print("Speak naturally. Ctrl+C to stop.")

        await asyncio.gather(
            receive_events(),
            send_audio(),
        )


if __name__ == "__main__":

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Disconnected.")