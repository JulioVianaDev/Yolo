"""
Ferramenta de calibração de zonas.

Abre um frame da câmera/vídeo e permite desenhar polígonos clicando
com o mouse. Ao finalizar cada polígono, o JSON correspondente é
impresso no terminal para copiar/colar no config.json.

Controles:
  clique esquerdo  -> adiciona um ponto ao polígono atual
  'n'              -> finaliza o polígono atual e inicia um novo
  'u'               -> desfaz o último ponto
  's'              -> salva (imprime) todos os polígonos no terminal
  'q'              -> sai

Uso:
  python tools/draw_zones.py --source 0
  python tools/draw_zones.py --source rtsp://usuario:senha@ip:554/...
"""

import argparse
import json

import cv2

current_polygon = []
all_polygons = []


def on_mouse(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        current_polygon.append([x, y])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="0", help="Índice de webcam, caminho de vídeo ou URL RTSP")
    args = parser.parse_args()

    source = int(args.source) if args.source.isdigit() else args.source

    cap = cv2.VideoCapture(source)
    ok, frame = cap.read()
    if not ok:
        print("[ERRO] Não foi possível ler um frame da fonte informada.")
        return
    cap.release()

    base_frame = frame.copy()
    cv2.namedWindow("Calibracao de Zonas")
    cv2.setMouseCallback("Calibracao de Zonas", on_mouse)

    print("Instruções: clique para adicionar pontos | 'n' novo polígono | 'u' desfazer | 's' salvar | 'q' sair")

    while True:
        display = base_frame.copy()

        for poly in all_polygons:
            pts = [tuple(p) for p in poly]
            for j in range(len(pts)):
                cv2.line(display, pts[j], pts[(j + 1) % len(pts)], (0, 255, 0), 2)

        if current_polygon:
            for j, p in enumerate(current_polygon):
                cv2.circle(display, tuple(p), 4, (0, 0, 255), -1)
                if j > 0:
                    cv2.line(display, tuple(current_polygon[j - 1]), tuple(p), (0, 0, 255), 2)

        cv2.imshow("Calibracao de Zonas", display)
        key = cv2.waitKey(20) & 0xFF

        if key == ord("n"):
            if len(current_polygon) >= 3:
                all_polygons.append(current_polygon.copy())
            current_polygon.clear()

        elif key == ord("u") and current_polygon:
            current_polygon.pop()

        elif key == ord("s"):
            if len(current_polygon) >= 3:
                all_polygons.append(current_polygon.copy())
                current_polygon.clear()
            print(json.dumps(all_polygons, indent=2))

        elif key == ord("q"):
            break

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
