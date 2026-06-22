# Serviço de IA — Contagem de Produção (Frigorífico)

Só a parte de visão computacional, conforme pedido: câmera + tracking +
pose + contadores por funcionário, com visualização em tempo real numa
janela OpenCV. Sem API/backend/frontend por enquanto.

## Instalação

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

O modelo `yolo11n-pose.pt` é baixado automaticamente pelo Ultralytics na
primeira execução.

## Configuração

Edite `config.json`:

- `camera.source`: URL RTSP, caminho de vídeo ou índice de webcam.
- `workstations`: um polígono por funcionário (zona onde ele trabalha).
- `bays`: um polígono por baia de destino.
- `cooldownSeconds`: tempo mínimo entre dois eventos do mesmo funcionário (anti-duplicação).

### Calibrando os polígonos visualmente

Em vez de adivinhar coordenadas, use a ferramenta de calibração:

```bash
python tools/draw_zones.py --source 0
```

Clique para marcar os vértices do polígono, aperte `n` para fechar e
começar o próximo, e `s` para imprimir o JSON de todos os polígonos no
terminal. Copie o array de pontos para dentro de `workstations`/`bays`
no `config.json`.

## Rodando

```bash
# webcam local
python main.py --config config.json --source 0

# RTSP (DVR Intelbras)
python main.py --config config.json

# arquivo de vídeo para testes
python main.py --config config.json --source caminho/para/video.mp4
```

Aperte `q` na janela de vídeo para encerrar. Ao sair, os contadores
finais são impressos no terminal.

## Como funciona

1. **Tracking**: `YOLO11-pose` + `ByteTrack` (via `model.track(...)`)
   detecta pessoas e mantém um `track_id` persistente, já trazendo os
   keypoints da pose em cada detecção.
2. **Identificação do funcionário**: se um `track_id` permanecer mais de
   `dwellSeconds` dentro do polígono de uma estação, ele é associado ao
   funcionário daquela estação (`employee_assigner.py`).
3. **Detecção de produção**: monitora os punhos (esquerdo/direito).
   Quando a mão entra na zona de uma baia e depois retorna (sai da
   zona), conta-se um evento de produção para o funcionário
   (`production_detector.py`). Há um cooldown configurável para evitar
   contar o mesmo movimento várias vezes.
4. **Visualização**: zonas, esqueleto, caixas com nome do funcionário e
   um painel lateral com os contadores em tempo real (`visualizer.py`).

## Limitações conhecidas / próximos passos

- A detecção atual é baseada em movimento corporal (heurística), não no
  pacote em si — é uma primeira versão funcional, mais simples de
  calibrar sem dataset próprio.
- Evolução planejada: treinar um modelo YOLO customizado para a classe
  `meat_package` e usar a detecção do objeto real como confirmação do
  evento (reduz falsos positivos por gestos sem produto).
- Multi-câmera: o código atual processa uma fonte por execução; para
  várias câmeras, basta rodar um processo por câmera (cada um com seu
  próprio `config.json`/zonas) — a integração com o backend (quando for
  feita) pode orquestrar isso.
- Output: por enquanto os eventos só são exibidos na tela e no console.
  Quando o backend entrar, é só plugar uma chamada HTTP (`POST
  /events/production`) no ponto em que `triggered_bay` é retornado em
  `main.py`.

## Estrutura dos arquivos

```text
config.json              # configuração de câmera, estações e baias
zones.py                 # polígonos das zonas (Shapely)
employee_assigner.py     # track_id -> funcionário (dwell time)
pose_utils.py            # extração de keypoints COCO (mãos, ombros)
production_detector.py   # máquina de estados + cooldown anti-duplicação
visualizer.py            # desenho de zonas, pose, boxes e painel de contadores
main.py                  # loop principal (captura -> tracking -> contagem -> visualização)
tools/draw_zones.py      # calibração visual dos polígonos
requirements.txt
```
