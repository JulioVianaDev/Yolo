"""
Serviço de IA - Contagem de Produção por Visão Computacional
==============================================================

Pipeline:
  1. Captura o stream (RTSP, webcam ou arquivo de vídeo)
  2. YOLO11-pose + ByteTrack: detecta pessoas, mantém ID persistente e extrai keypoints
  3. EmployeeAssigner: associa cada track_id a um funcionário (por tempo de permanência na estação)
  4. ProductionDetector: detecta entrada/saída da mão na zona da baia -> evento de produção
  5. Visualizer: desenha zonas, esqueleto, caixas e o painel de contadores em tempo real

Uso:
  python main.py --config config.json --source 0          # webcam local
  python main.py --config config.json                     # usa o source do config.json (ex: RTSP)
  python main.py --config config.json --source video.mp4  # arquivo de vídeo
"""

import argparse
import json
import time

import cv2
from ultralytics import YOLO

import visualizer as viz
from employee_assigner import EmployeeAssigner
from pose_utils import get_hands
from production_detector import ProductionDetector
from zones import ZoneManager


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def parse_args():
    parser = argparse.ArgumentParser(description="Contagem de produção por visão computacional")
    parser.add_argument("--config", default="config.json", help="Caminho do arquivo de configuração")
    parser.add_argument("--source", default=None,
                         help="RTSP, caminho de vídeo ou índice de webcam (sobrescreve o config.json)")
    parser.add_argument("--model", default="yolo11n-pose.pt", help="Modelo de pose YOLO11")
    parser.add_argument("--conf", type=float, default=0.4, help="Confiança mínima de detecção")
    parser.add_argument("--no-show", action="store_true", help="Não abrir janela de visualização")
    return parser.parse_args()


def main():
    args = parse_args()
    config = load_config(args.config)

    source = args.source if args.source is not None else config["camera"]["source"]
    # permite passar índice de webcam como string ("0") via CLI
    if isinstance(source, str) and source.isdigit():
        source = int(source)

    zone_manager = ZoneManager(config)
    assigner = EmployeeAssigner(zone_manager)
    detector = ProductionDetector(
        zone_manager,
        cooldown_seconds=config.get("cooldownSeconds", 2.0),
    )
    hand_conf_threshold = config.get("handConfThreshold", 0.3)

    print(f"[INFO] Carregando modelo {args.model}...")
    model = YOLO(args.model)

    print(f"[INFO] Iniciando captura de: {source}")
    results_stream = model.track(
        source=source,
        conf=args.conf,
        persist=True,
        tracker="bytetrack.yaml",
        stream=True,
        verbose=False,
    )

    prev_time = time.time()
    fps = 0.0
    show_window = not args.no_show

    try:
        for result in results_stream:
            now = time.time()
            frame = result.orig_img.copy()
            frame = viz.draw_zones(frame, zone_manager)

            boxes = result.boxes
            keypoints_all = result.keypoints

            if boxes is not None and boxes.id is not None:
                track_ids = boxes.id.int().cpu().tolist()
                xyxy = boxes.xyxy.cpu().tolist()

                for i, track_id in enumerate(track_ids):
                    box = xyxy[i]
                    # ponto de referência: base (pés), aproxima melhor a posição real na estação
                    ref_point = ((box[0] + box[2]) / 2, box[3])

                    employee_name = assigner.update(track_id, ref_point, now)

                    keypoints = None
                    if keypoints_all is not None and i < len(keypoints_all.data):
                        keypoints = keypoints_all.data[i].cpu().tolist()

                    if keypoints is not None:
                        viz.draw_pose(frame, keypoints)
                        hands = get_hands(keypoints, conf_threshold=hand_conf_threshold)
                        triggered_bay = detector.update(track_id, employee_name, hands, now)

                        if triggered_bay:
                            total = detector.counters[employee_name]
                            print(f"[EVENTO] {employee_name} -> {triggered_bay} | total: {total}")

                    viz.draw_track_box(frame, box, track_id, employee_name)

            dt = now - prev_time
            prev_time = now
            if dt > 0:
                fps = (fps * 0.9) + (0.1 * (1.0 / dt))  # média móvel simples

            frame = viz.draw_counters_panel(frame, detector.get_counts(), fps)

            if show_window:
                cv2.imshow("Contagem de Producao - Frigorifico", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

    except KeyboardInterrupt:
        print("\n[INFO] Interrompido pelo usuário.")
    finally:
        cv2.destroyAllWindows()
        print("[INFO] Contagem final:", detector.get_counts())


if __name__ == "__main__":
    main()
