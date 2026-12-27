"""Persistencia local de turnos en un archivo JSON."""

import json
from datetime import date, time
from pathlib import Path

from .models import Turno


def guardar_turnos(turnos: list[Turno], ruta: str | Path) -> None:
    """Escribe la lista de turnos en un archivo JSON local."""
    datos = [_turno_a_dict(turno) for turno in turnos]
    Path(ruta).write_text(
        json.dumps(datos, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def cargar_turnos(ruta: str | Path) -> list[Turno]:
    """Lee un archivo JSON local y reconstruye la lista de turnos."""
    contenido = Path(ruta).read_text(encoding="utf-8")
    datos = json.loads(contenido)
    if not isinstance(datos, list):
        raise ValueError("El archivo JSON debe contener una lista de turnos.")
    return [_turno_desde_dict(item) for item in datos]


def _turno_a_dict(turno: Turno) -> dict[str, str | int]:
    return {
        "id": turno.id,
        "cliente": turno.cliente,
        "recurso": turno.recurso,
        "fecha": turno.fecha.isoformat(),
        "hora_inicio": turno.hora_inicio.isoformat(),
        "duracion_min": turno.duracion_min,
        "estado": turno.estado,
    }


def _turno_desde_dict(datos: dict[str, object]) -> Turno:
    duracion_min = datos["duracion_min"]
    if isinstance(duracion_min, bool) or not isinstance(duracion_min, int):
        raise ValueError("La duración debe ser un número entero de minutos.")
    return Turno(
        id=str(datos["id"]),
        cliente=str(datos["cliente"]),
        recurso=str(datos["recurso"]),
        fecha=date.fromisoformat(str(datos["fecha"])),
        hora_inicio=time.fromisoformat(str(datos["hora_inicio"])),
        duracion_min=duracion_min,
        estado=str(datos["estado"]),
    )
