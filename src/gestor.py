"""Gestor en memoria de turnos, sin superposiciones por recurso y fecha."""

from datetime import datetime, timedelta

from .models import Turno

ESTADO_CANCELADO = "cancelado"


class GestorTurnos:
    """Agrega, lista y cancela turnos de distintos recursos."""

    def __init__(self) -> None:
        self._turnos: list[Turno] = []

    def agregar_turno(self, turno: Turno) -> None:
        """Incorpora un turno si su id es nuevo y no pisa otro activo."""
        if self._buscar_por_id(turno.id) is not None:
            raise ValueError(f"Ya existe un turno con id '{turno.id}'.")
        if self._esta_activo(turno):
            for existente in self._turnos:
                if self._esta_activo(existente) and self._se_superponen(turno, existente):
                    raise ValueError(
                        "El turno se superpone con otro del mismo recurso y fecha."
                    )
        self._turnos.append(turno)

    def listar_turnos(self) -> list[Turno]:
        """Devuelve los turnos registrados, incluidos los cancelados."""
        return list(self._turnos)

    def cancelar_turno(self, id: str) -> None:
        """Marca el turno como cancelado para liberar su horario."""
        turno = self._buscar_por_id(id)
        if turno is None:
            raise ValueError(f"No existe un turno con id '{id}'.")
        if not self._esta_activo(turno):
            raise ValueError(f"El turno '{id}' ya está cancelado.")
        turno.estado = ESTADO_CANCELADO

    def _buscar_por_id(self, id: str) -> Turno | None:
        for turno in self._turnos:
            if turno.id == id:
                return turno
        return None

    @staticmethod
    def _esta_activo(turno: Turno) -> bool:
        return turno.estado.strip().lower() != ESTADO_CANCELADO

    @staticmethod
    def _se_superponen(turno: Turno, otro: Turno) -> bool:
        if turno.fecha != otro.fecha or turno.recurso != otro.recurso:
            return False
        inicio = datetime.combine(turno.fecha, turno.hora_inicio)
        fin = inicio + timedelta(minutes=turno.duracion_min)
        inicio_otro = datetime.combine(otro.fecha, otro.hora_inicio)
        fin_otro = inicio_otro + timedelta(minutes=otro.duracion_min)
        return inicio < fin_otro and inicio_otro < fin
