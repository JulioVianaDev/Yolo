"""
Atribui um track_id (vindo do ByteTrack) a um nome de funcionário,
com base no tempo de permanência (dwell time) dentro da zona da estação.

Regra (conforme especificação):
  Se um track permanecer mais de N segundos dentro da região da estação,
  esse track passa a ser identificado como o funcionário daquela estação.

Uma vez atribuído, o vínculo é mantido (mesmo que o funcionário se mova
um pouco para fora da zona), até que o track desapareça.
"""

import time


class EmployeeAssigner:
    def __init__(self, zone_manager):
        self.zone_manager = zone_manager
        self._dwell_start: dict[int, tuple[str, float]] = {}   # track_id -> (workstation_id, start_time)
        self._assigned: dict[int, str] = {}                    # track_id -> employee_name

    def update(self, track_id: int, point, now: float | None = None) -> str | None:
        """
        Atualiza o estado de permanência do track e retorna o nome do
        funcionário associado (ou None se ainda não atribuído).
        """
        now = now or time.time()

        if track_id in self._assigned:
            return self._assigned[track_id]

        ws = self.zone_manager.find_workstation(point)

        if ws is None:
            self._dwell_start.pop(track_id, None)
            return None

        entry = self._dwell_start.get(track_id)
        if entry is None or entry[0] != ws.id:
            self._dwell_start[track_id] = (ws.id, now)
            return None

        _, start_time = entry
        if now - start_time >= ws.dwell_seconds:
            self._assigned[track_id] = ws.employee_name
            return ws.employee_name

        return None

    def release(self, track_id: int):
        """Chamar quando um track deixa de existir (pessoa saiu de cena)."""
        self._assigned.pop(track_id, None)
        self._dwell_start.pop(track_id, None)

    def get_employee(self, track_id: int) -> str | None:
        return self._assigned.get(track_id)
