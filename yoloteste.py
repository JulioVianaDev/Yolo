import cv2
import os

video = "2026-06-21 16-42-01.mp4"
saida = "frames"

os.makedirs(saida, exist_ok=True)

cap = cv2.VideoCapture(video)

contador = 0

while True:
    ret, frame = cap.read()

    if not ret:
        break

    # salva 1 frame por segundo
    if contador % 30 == 0:
        cv2.imwrite(f"{saida}/frame_{contador}.jpg", frame)

    contador += 1

cap.release()