"""
Utilitários para extrair pontos-chave (keypoints) do modelo de pose
yolo11n-pose.pt, que segue o layout COCO de 17 keypoints.
"""

COCO_KEYPOINTS = {
    "nose": 0,
    "left_eye": 1,
    "right_eye": 2,
    "left_ear": 3,
    "right_ear": 4,
    "left_shoulder": 5,
    "right_shoulder": 6,
    "left_elbow": 7,
    "right_elbow": 8,
    "left_wrist": 9,
    "right_wrist": 10,
    "left_hip": 11,
    "right_hip": 12,
    "left_knee": 13,
    "right_knee": 14,
    "left_ankle": 15,
    "right_ankle": 16,
}

# Pares de índices usados para desenhar o "esqueleto"
SKELETON_EDGES = [
    (5, 7), (7, 9), (6, 8), (8, 10),         # braços
    (5, 6), (5, 11), (6, 12), (11, 12),      # tronco
    (11, 13), (13, 15), (12, 14), (14, 16),  # pernas
]


def get_keypoint(keypoints, name: str, conf_threshold: float = 0.3):
    """
    keypoints: lista/array no formato [[x, y, conf], ...] com 17 entradas (COCO).
    Retorna (x, y) ou None se a confiança estiver abaixo do limiar.
    """
    idx = COCO_KEYPOINTS[name]
    x, y, conf = keypoints[idx]
    if conf < conf_threshold:
        return None
    return (float(x), float(y))


def get_hands(keypoints, conf_threshold: float = 0.3) -> dict:
    """
    Retorna um dicionário com a posição das mãos (punhos) e ombros,
    úteis para a lógica de detecção de produção.
    """
    return {
        "left_wrist": get_keypoint(keypoints, "left_wrist", conf_threshold),
        "right_wrist": get_keypoint(keypoints, "right_wrist", conf_threshold),
        "left_shoulder": get_keypoint(keypoints, "left_shoulder", conf_threshold),
        "right_shoulder": get_keypoint(keypoints, "right_shoulder", conf_threshold),
    }
