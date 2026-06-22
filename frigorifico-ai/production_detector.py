"""
Detecção de eventos de produção a partir do movimento das mãos (punhos),
sem depender de um detector de objetos para o pacote/peça.

Lógica (versão inicial, conforme especificação):
  1. Mão fora da zona da baia (estado OUTSIDE)
  2. Mão entra na zona da baia (estado INSIDE)
  3. Mão sai novamente da zona da baia (retorno) -> EVENTO CONTABILIZADO

Anti-duplicação: após contabilizar um evento para um funcionário,
um cooldown configurável impede nova contagem por algum tempo,
evitando contar múltiplas vezes o mesmo movimento (ex: ajustes de mão
dentro/fora da borda da zona).
"""

import time


class HandState:
    OUTSIDE = "outside"
    INSIDE = "inside"


class ProductionDetector:
    def __init__(self, zone_manager, cooldown_seconds: float = 2.0):
        self.zone_manager = zone_manager
        self.cooldown_seconds = cooldown_seconds

        # (track_id, hand_name) -> HandState
        self._hand_state: dict[tuple, str] = {}
        # (track_id, hand_name) -> bay_id (qual baia a mão entrou)
        self._hand_bay: dict[tuple, str] = {}

        # employee_name -> timestamp do último evento contabilizado
        self._last_event_time: dict[str, float] = {}
        # employee_name -> contador total
        self.counters: dict[str, int] = {}

    def _in_cooldown(self, employee_name: str, now: float) -> bool:
        last = self._last_event_time.get(employee_name)
        return last is not None and (now - last) < self.cooldown_seconds

    def update(self, track_id: int, employee_name: str | None, hands: dict, now: float | None = None) -> str | None:
        """
        hands: dict com 'left_wrist' e 'right_wrist' como (x, y) ou None.
        Retorna o nome da baia se um evento foi contabilizado neste frame
        para este track, ou None caso contrário.
        """
        now = now or time.time()

        if employee_name is None:
            return None

        for hand_name in ("left_wrist", "right_wrist"):
            point = hands.get(hand_name)
            if point is None:
                continue

            key = (track_id, hand_name)
            current_state = self._hand_state.get(key, HandState.OUTSIDE)
            bay = self.zone_manager.find_bay(point)

            if bay is not None and current_state == HandState.OUTSIDE:
                # mão entrou na baia
                self._hand_state[key] = HandState.INSIDE
                self._hand_bay[key] = bay.id

            elif bay is None and current_state == HandState.INSIDE:
                # mão retornou (saiu da baia após ter entrado) -> evento
                self._hand_state[key] = HandState.OUTSIDE
                bay_id = self._hand_bay.pop(key, None)

                if not self._in_cooldown(employee_name, now):
                    self.counters[employee_name] = self.counters.get(employee_name, 0) + 1
                    self._last_event_time[employee_name] = now
                    return bay_id

        return None

    def get_counts(self) -> dict:
        return dict(self.counters)

    def release(self, track_id: int):
        """Chamar quando o track desaparece, para limpar estado pendente."""
        for hand_name in ("left_wrist", "right_wrist"):
            key = (track_id, hand_name)
            self._hand_state.pop(key, None)
            self._hand_bay.pop(key, None)
