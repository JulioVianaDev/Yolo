# Sistema de Contagem de Produção em Frigorífico por Visão Computacional

## Objetivo

Desenvolver um sistema de visão computacional capaz de monitorar funcionários em uma sala de desossa/embalagem de carnes e contabilizar automaticamente a quantidade de peças ou pacotes lançados em baias de armazenamento.

O sistema deverá:

* Identificar funcionários em tempo real.
* Atribuir um ID persistente para cada funcionário.
* Definir zonas de trabalho por funcionário.
* Definir baias de destino.
* Detectar eventos de produção.
* Contabilizar quantos itens cada funcionário produziu.
* Disponibilizar dashboard em tempo real.
* Armazenar histórico para relatórios.

---

# Arquitetura

## Monorepo NX

Estrutura:

```text
apps/
├── api/
├── web/
├── ai-service/

libs/
├── shared-types/
├── database/
└── utils/
```

---

# Backend

## Stack

* NestJS
* TypeScript
* PostgreSQL
* Prisma ORM
* Redis
* Socket.IO

### Responsabilidades

* Receber eventos do serviço de IA
* Salvar contagens
* Expor APIs REST
* Enviar atualizações em tempo real via WebSocket

---

# Frontend

## Stack

* React
* Vite
* Tailwind
* Tanstack Query
* Recharts

### Funcionalidades

### Dashboard

Mostrar:

* Produção por funcionário
* Produção por hora
* Produção diária
* Ranking de produtividade
* Funcionários ativos
* Último evento detectado

### Configuração

Permitir:

* Desenhar zonas dos funcionários
* Desenhar zonas das baias
* Configurar câmeras
* Ajustar parâmetros de detecção

---

# Serviço de IA

## Stack

Python 3.12

Bibliotecas:

```bash
pip install ultralytics
pip install supervision
pip install opencv-python
pip install numpy
pip install torch
pip install requests
pip install shapely
```

---

# Entrada de Vídeo

Consumir stream RTSP de DVR Intelbras.

Exemplo:

```text
rtsp://usuario:senha@ip:554/cam/realmonitor?channel=1&subtype=0
```

O sistema deve suportar múltiplas câmeras.

---

# Rastreamento de Pessoas

Utilizar:

* YOLO11
* ByteTrack

Objetivo:

Detectar pessoas e manter IDs persistentes.

Exemplo:

```json
{
  "track_id": 15,
  "class": "person",
  "confidence": 0.97
}
```

---

# Mapeamento dos Funcionários

Cada estação de trabalho possui uma região poligonal.

Exemplo:

```json
{
  "employee": "João",
  "polygon": [
    [100,200],
    [300,200],
    [300,500],
    [100,500]
  ]
}
```

Regra:

Se um track permanecer mais de 5 segundos dentro da região:

```text
track_id 15 => João
```

---

# Zonas de Baias

Cada baia deve possuir um polígono.

Exemplo:

```json
{
  "id": 1,
  "name": "Baia A",
  "polygon": [...]
}
```

---

# Estratégia de Detecção de Produção

Não detectar pacote diretamente inicialmente.

Detectar evento através do movimento corporal.

---

# Pose Estimation

Utilizar:

```python
yolo11n-pose.pt
```

Extrair:

* Ombro esquerdo
* Ombro direito
* Cotovelo esquerdo
* Cotovelo direito
* Mão esquerda
* Mão direita

---

# Lógica Inicial

Detectar sequência:

```text
1. Mão próxima da mesa
2. Movimento para frente
3. Entrada da mão na zona da baia
4. Retorno da mão
```

Quando sequência concluída:

```text
contador += 1
```

---

# Sistema Anti-Duplicação

Após contabilizar um evento:

Criar cooldown configurável.

Exemplo:

```text
2 segundos
```

Durante cooldown:

```text
não contabilizar novamente
```

---

# Evolução Futura

Adicionar detecção de objetos.

Treinar modelo customizado YOLO.

Classe:

```text
meat_package
```

Dataset:

* Pacotes embalados
* Diferentes pesos
* Diferentes embalagens
* Diferentes iluminações

---

# Banco de Dados

## Employee

```prisma
model Employee {
  id        String @id @default(uuid())
  name      String
  createdAt DateTime @default(now())
}
```

---

## Camera

```prisma
model Camera {
  id        String @id @default(uuid())
  name      String
  rtspUrl   String
  createdAt DateTime @default(now())
}
```

---

## Workstation

```prisma
model Workstation {
  id          String @id @default(uuid())
  employeeId  String
  cameraId    String
  polygon     Json
}
```

---

## Bay

```prisma
model Bay {
  id        String @id @default(uuid())
  name      String
  polygon   Json
}
```

---

## ProductionEvent

```prisma
model ProductionEvent {
  id          String   @id @default(uuid())
  employeeId  String
  cameraId    String
  bayId       String?
  timestamp   DateTime @default(now())
}
```

---

# API

## Produção Atual

```http
GET /production/live
```

Resposta:

```json
{
  "employees": [
    {
      "name": "João",
      "count": 235
    }
  ]
}
```

---

## Produção Diária

```http
GET /production/day
```

---

## Ranking

```http
GET /production/ranking
```

---

# Comunicação IA -> Backend

Endpoint:

```http
POST /events/production
```

Payload:

```json
{
  "employeeId": "uuid",
  "cameraId": "uuid",
  "bayId": "uuid",
  "timestamp": "2026-06-20T10:00:00Z"
}
```

---

# Dashboard em Tempo Real

Utilizar Socket.IO.

Evento:

```json
{
  "type": "production",
  "employee": "João",
  "count": 236
}
```

---

# Logs

Registrar:

* início de processamento
* perda de stream RTSP
* reconexão
* detecções
* erros de inferência

---

# Métricas

Expor Prometheus:

```text
fps
cpu_usage
gpu_usage
active_tracks
events_per_minute
```

---

# Docker

Criar:

```text
docker-compose.yml
```

Serviços:

* postgres
* redis
* api
* web
* ai-service

---

# Objetivo Final

O sistema deve permitir visualizar em tempo real:

* Quantos itens cada funcionário produziu.
* Histórico de produção.
* Ranking diário.
* Produção por hora.
* Produção por câmera.
* Produção por baia.

Toda a arquitetura deve ser modular para permitir futuramente substituir a detecção por movimento corporal por um modelo treinado para detectar diretamente pacotes de carne.
