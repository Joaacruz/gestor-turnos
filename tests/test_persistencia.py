"""Prueba rápida de guardar y cargar turnos en JSON."""

import tempfile
import unittest
from datetime import date, time
from pathlib import Path

from src.models import Turno
from src.persistencia import cargar_turnos, guardar_turnos


class TestPersistencia(unittest.TestCase):
    def test_guardar_y_cargar_turnos(self) -> None:
        turno = Turno(
            "1",
            "Ana Pérez",
            "cancha-1",
            date(2026, 12, 27),
            time(10, 30),
            60,
            "reservado",
        )

        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "turnos.json"
            guardar_turnos([turno], ruta)
            cargados = cargar_turnos(ruta)

        self.assertEqual(len(cargados), 1)
        cargado = cargados[0]
        self.assertEqual(cargado.id, turno.id)
        self.assertEqual(cargado.cliente, turno.cliente)
        self.assertEqual(cargado.recurso, turno.recurso)
        self.assertEqual(cargado.fecha, turno.fecha)
        self.assertEqual(cargado.hora_inicio, turno.hora_inicio)
        self.assertEqual(cargado.duracion_min, turno.duracion_min)
        self.assertEqual(cargado.estado, turno.estado)


if __name__ == "__main__":
    unittest.main()
