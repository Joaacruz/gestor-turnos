"""Menú de consola para gestionar turnos y guardarlos en JSON."""

import json
import sys
from datetime import date, time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.gestor import GestorTurnos
from src.models import Turno
from src.persistencia import cargar_turnos, guardar_turnos

RUTA_TURNOS = RAIZ / "data" / "turnos.json"


def cargar_inicial(gestor: GestorTurnos, ruta: Path) -> None:
    """Carga los turnos del JSON si el archivo ya existe."""
    if not ruta.is_file():
        print("No hay turnos guardados. Se empieza con la lista vacía.")
        return
    turnos = cargar_turnos(ruta)
    cargados = 0
    for turno in turnos:
        try:
            gestor.agregar_turno(turno)
        except ValueError as error:
            print(f"No se cargó el turno '{turno.id}': {error}")
            continue
        cargados += 1
    print(f"Se cargaron {cargados} turnos desde {ruta}.")


def guardar_cambios(gestor: GestorTurnos, ruta: Path) -> None:
    """Escribe la lista actual de turnos en el JSON local."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    guardar_turnos(gestor.listar_turnos(), ruta)


def registrar_turno(gestor: GestorTurnos, ruta: Path, turno: Turno) -> None:
    """Agrega un turno y guarda el archivo."""
    gestor.agregar_turno(turno)
    guardar_cambios(gestor, ruta)


def cancelar(gestor: GestorTurnos, ruta: Path, id_turno: str) -> None:
    """Cancela un turno por id y guarda el archivo."""
    gestor.cancelar_turno(id_turno)
    guardar_cambios(gestor, ruta)


def mostrar_menu() -> None:
    print()
    print("Gestor de turnos")
    print("1. Agregar turno")
    print("2. Listar turnos")
    print("3. Cancelar turno")
    print("4. Salir")


def listar(gestor: GestorTurnos) -> None:
    turnos = gestor.listar_turnos()
    if not turnos:
        print("No hay turnos.")
        return
    for turno in turnos:
        print(
            f"{turno.id} | {turno.cliente} | {turno.recurso} | "
            f"{turno.fecha.isoformat()} {turno.hora_inicio.strftime('%H:%M')} | "
            f"{turno.duracion_min} min | {turno.estado}"
        )


def leer_turno() -> Turno | None:
    """Pide los datos de un turno. Devuelve None si son inválidos."""
    try:
        id_turno = input("Id: ").strip()
        cliente = input("Cliente: ").strip()
        recurso = input("Recurso: ").strip()
        fecha_texto = input("Fecha (YYYY-MM-DD): ").strip()
        hora_texto = input("Hora de inicio (HH:MM): ").strip()
        duracion_texto = input("Duración (minutos): ").strip()
        estado = input("Estado [reservado]: ").strip() or "reservado"
        if not id_turno or not cliente or not recurso:
            raise ValueError("Id, cliente y recurso son obligatorios.")
        return Turno(
            id_turno,
            cliente,
            recurso,
            date.fromisoformat(fecha_texto),
            time.fromisoformat(hora_texto),
            int(duracion_texto),
            estado,
        )
    except ValueError as error:
        print(f"Datos inválidos: {error}")
        return None


def main() -> None:
    gestor = GestorTurnos()
    try:
        cargar_inicial(gestor, RUTA_TURNOS)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(f"No se pudieron cargar los turnos: {error}")

    while True:
        mostrar_menu()
        try:
            opcion = input("Opción: ").strip()
        except (EOFError, KeyboardInterrupt):
            opcion = "4"

        if opcion == "1":
            turno = leer_turno()
            if turno is None:
                continue
            try:
                registrar_turno(gestor, RUTA_TURNOS, turno)
            except (ValueError, OSError) as error:
                print(f"No se pudo agregar el turno: {error}")
            else:
                print("Turno agregado y guardado.")
        elif opcion == "2":
            listar(gestor)
        elif opcion == "3":
            id_turno = input("Id del turno a cancelar: ").strip()
            try:
                cancelar(gestor, RUTA_TURNOS, id_turno)
            except (ValueError, OSError) as error:
                print(f"No se pudo cancelar el turno: {error}")
            else:
                print("Turno cancelado y guardado.")
        elif opcion == "4":
            try:
                guardar_cambios(gestor, RUTA_TURNOS)
            except OSError as error:
                print(f"No se pudieron guardar los turnos: {error}")
            else:
                print(f"Cambios guardados en {RUTA_TURNOS}.")
            break
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    main()
