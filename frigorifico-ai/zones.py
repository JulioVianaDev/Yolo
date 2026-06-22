"""
Gerenciamento das zonas poligonais: estações de trabalho (workstations)
e baias de destino (bays). Usa Shapely para teste de ponto-dentro-do-polígono.
"""

from shapely.geometry import Point, Polygon


class Zone:
    def __init__(self, zone_id: str, name: str, polygon_points: list):
        self.id = zone_id
        self.name = name
        self.polygon = Polygon(polygon_points)

    def contains(self, point) -> bool:
        if point is None:
            return False
        return self.polygon.contains(Point(point))


class WorkstationZone(Zone):
    def __init__(self, zone_id: str, employee_name: str, polygon_points: list, dwell_seconds: float = 5.0):
        super().__init__(zone_id, employee_name, polygon_points)
        self.employee_name = employee_name
        self.dwell_seconds = dwell_seconds


class ZoneManager:
    """
    Carrega e consulta as zonas definidas no config.json.
    """

    def __init__(self, config: dict):
        self.workstations = [
            WorkstationZone(
                zone_id=w["id"],
                employee_name=w["employeeName"],
                polygon_points=w["polygon"],
                dwell_seconds=w.get("dwellSeconds", config.get("dwellSecondsDefault", 5.0)),
            )
            for w in config.get("workstations", [])
        ]

        self.bays = [
            Zone(zone_id=b["id"], name=b["name"], polygon_points=b["polygon"])
            for b in config.get("bays", [])
        ]

    def find_workstation(self, point) -> WorkstationZone | None:
        for ws in self.workstations:
            if ws.contains(point):
                return ws
        return None

    def find_bay(self, point) -> Zone | None:
        for bay in self.bays:
            if bay.contains(point):
                return bay
        return None
