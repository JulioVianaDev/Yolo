from ultralytics import YOLO
import cv2
import os

model = YOLO("yolo11n.pt")

for arquivo in os.listdir("frames_sample"):
    img = cv2.imread(f"frames_sample/{arquivo}")

    results = model(img)

    pessoas = 0

    for box in results[0].boxes:
        if int(box.cls[0]) == 0:
            pessoas += 1

    print(arquivo, "->", pessoas)