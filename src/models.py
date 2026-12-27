"""Modelo de un turno reservable."""

from datetime import date, time


class Turno:
    """Reserva de un recurso en una fecha y hora, con duración en minutos."""

    def __init__(
        self,
        id: str,
        cliente: str,
        recurso: str,
        fecha: date,
        hora_inicio: time,
        duracion_min: int,
        estado: str,
    ) -> None:
        self.validar_duracion(duracion_min)
        self.id = id
        self.cliente = cliente
        self.recurso = recurso
        self.fecha = fecha
        self.hora_inicio = hora_inicio
        self.duracion_min = duracion_min
        self.estado = estado

    @staticmethod
    def validar_duracion(duracion_min: int) -> None:
        """Exige que la duración sea un entero de minutos mayor que cero."""
        if not isinstance(duracion_min, int) or isinstance(duracion_min, bool):
            raise ValueError("La duración debe ser un número entero de minutos.")
        if duracion_min <= 0:
            raise ValueError("La duración debe ser positiva.")
