"""Pruebas del gestor de turnos."""

import unittest
from datetime import date, time

from src.gestor import ESTADO_CANCELADO, GestorTurnos
from src.models import Turno


class TestGestorTurnos(unittest.TestCase):
    def setUp(self) -> None:
        self.gestor = GestorTurnos()
        self.fecha = date(2026, 12, 27)
        self.recurso = "cancha-1"

    def _turno(
        self,
        id: str,
        hora: int,
        minuto: int,
        duracion_min: int,
        estado: str = "reservado",
    ) -> Turno:
        return Turno(
            id,
            "Ana",
            self.recurso,
            self.fecha,
            time(hora, minuto),
            duracion_min,
            estado,
        )

    def test_agregar_turno_valido(self) -> None:
        turno = self._turno("1", 10, 0, 60)
        self.gestor.agregar_turno(turno)

        listados = self.gestor.listar_turnos()
        self.assertEqual(listados, [turno])

    def test_rechazar_duracion_invalida(self) -> None:
        with self.assertRaises(ValueError):
            self._turno("1", 10, 0, 0)
        with self.assertRaises(ValueError):
            self._turno("2", 10, 0, -30)

    def test_rechazar_superposicion_de_horarios(self) -> None:
        self.gestor.agregar_turno(self._turno("1", 10, 0, 60))

        with self.assertRaises(ValueError):
            self.gestor.agregar_turno(self._turno("2", 10, 30, 60))

        self.assertEqual(len(self.gestor.listar_turnos()), 1)

    def test_aceptar_turnos_pegados_en_el_limite(self) -> None:
        self.gestor.agregar_turno(self._turno("1", 10, 0, 60))
        self.gestor.agregar_turno(self._turno("2", 11, 0, 60))

        ids = [turno.id for turno in self.gestor.listar_turnos()]
        self.assertEqual(ids, ["1", "2"])

    def test_cancelar_turno_libera_el_horario(self) -> None:
        self.gestor.agregar_turno(self._turno("1", 10, 0, 60))
        self.gestor.cancelar_turno("1")

        self.assertEqual(self.gestor.listar_turnos()[0].estado, ESTADO_CANCELADO)
        self.gestor.agregar_turno(self._turno("2", 10, 0, 60))
        self.assertEqual(len(self.gestor.listar_turnos()), 2)


if __name__ == "__main__":
    unittest.main()
