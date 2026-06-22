import asyncio
from aiohttp import web
from aiortc import RTCPeerConnection, RTCSessionDescription
from ultralytics import YOLO
import cv2
import numpy as np

pcs = set()

model = YOLO("yolo11n.pt")


async def whip(request):
    offer_sdp = await request.text()

    pc = RTCPeerConnection()
    pcs.add(pc)

    @pc.on("track")
    async def on_track(track):
        print("Track recebida:", track.kind)

        if track.kind != "video":
            return

        while True:
            try:
                frame = await track.recv()

                img = frame.to_ndarray(format="bgr24")

                results = model.track(
                    img,
                    persist=True,
                    tracker="bytetrack.yaml",
                    verbose=False
                )

                annotated = results[0].plot()

                cv2.imshow("YOLO Server", annotated)

                if cv2.waitKey(1) == ord("q"):
                    break

            except Exception as e:
                print("Track encerrada:", e)
                break

    offer = RTCSessionDescription(
        sdp=offer_sdp,
        type="offer"
    )

    await pc.setRemoteDescription(offer)

    answer = await pc.createAnswer()

    await pc.setLocalDescription(answer)

    return web.Response(
        text=pc.localDescription.sdp,
        content_type="application/sdp"
    )


async def shutdown(app):
    coros = [pc.close() for pc in pcs]
    await asyncio.gather(*coros)


app = web.Application()

app.router.add_post("/whip/camera1", whip)

app.on_shutdown.append(shutdown)

web.run_app(
    app,
    host="0.0.0.0",
    port=8080
)