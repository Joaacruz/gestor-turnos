"""Interfaz web local del gestor de turnos, sin dependencias externas."""

import json
import sys
from datetime import date, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qs, urlparse

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from src.gestor import GestorTurnos
from src.models import Turno
from src.persistencia import cargar_turnos, guardar_turnos

RUTA_TURNOS = RAIZ / "data" / "turnos.json"
RUTA_INDEX = Path(__file__).resolve().parent / "index.html"
PUERTO = 8000

gestor = GestorTurnos()
candado = Lock()


def cargar_inicial() -> None:
    """Carga data/turnos.json si el archivo ya existe."""
    if not RUTA_TURNOS.is_file():
        return
    for turno in cargar_turnos(RUTA_TURNOS):
        try:
            gestor.agregar_turno(turno)
        except ValueError as error:
            print(f"No se cargó el turno '{turno.id}': {error}")


def guardar() -> None:
    """Persiste la lista actual de turnos."""
    RUTA_TURNOS.parent.mkdir(parents=True, exist_ok=True)
    guardar_turnos(gestor.listar_turnos(), RUTA_TURNOS)


def turno_a_dict(turno: Turno) -> dict[str, str | int]:
    return {
        "id": turno.id,
        "cliente": turno.cliente,
        "recurso": turno.recurso,
        "fecha": turno.fecha.isoformat(),
        "hora_inicio": turno.hora_inicio.strftime("%H:%M"),
        "duracion_min": turno.duracion_min,
        "estado": turno.estado,
    }


def listar_filtrado(fecha: str, recurso: str) -> list[dict[str, str | int]]:
    fecha = fecha.strip()
    recurso_buscado = recurso.strip().casefold()
    resultado: list[dict[str, str | int]] = []
    for turno in gestor.listar_turnos():
        if fecha and turno.fecha.isoformat() != fecha:
            continue
        if recurso_buscado and recurso_buscado not in turno.recurso.casefold():
            continue
        resultado.append(turno_a_dict(turno))
    return resultado


def turno_desde_datos(datos: dict[str, object]) -> Turno:
    id_turno = str(datos.get("id", "")).strip()
    cliente = str(datos.get("cliente", "")).strip()
    recurso = str(datos.get("recurso", "")).strip()
    estado = str(datos.get("estado", "")).strip() or "reservado"
    if not id_turno or not cliente or not recurso:
        raise ValueError("Id, cliente y recurso son obligatorios.")

    try:
        fecha = date.fromisoformat(str(datos.get("fecha", "")).strip())
    except ValueError:
        raise ValueError("La fecha debe tener formato YYYY-MM-DD.") from None
    try:
        hora_inicio = time.fromisoformat(str(datos.get("hora_inicio", "")).strip())
    except ValueError:
        raise ValueError("La hora debe tener formato HH:MM.") from None

    duracion = datos.get("duracion_min")
    if isinstance(duracion, str) and duracion.strip().lstrip("-").isdigit():
        duracion = int(duracion.strip())
    if isinstance(duracion, bool) or not isinstance(duracion, int):
        raise ValueError("La duración debe ser un número entero de minutos.")

    return Turno(id_turno, cliente, recurso, fecha, hora_inicio, duracion, estado)


class Manejador(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        ruta = urlparse(self.path)
        if ruta.path in ("/", "/index.html"):
            self._enviar_index()
            return
        if ruta.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        if ruta.path == "/api/turnos":
            consulta = parse_qs(ruta.query)
            fecha = consulta.get("fecha", [""])[0]
            recurso = consulta.get("recurso", [""])[0]
            with candado:
                turnos = listar_filtrado(fecha, recurso)
            self._json(200, {"turnos": turnos})
            return
        self._json(404, {"error": "No encontrado."})

    def do_POST(self) -> None:
        ruta = urlparse(self.path).path
        try:
            datos = self._leer_json()
        except ValueError as error:
            self._json(400, {"error": str(error)})
            return

        if ruta == "/api/turnos":
            self._agregar(datos)
            return
        if ruta == "/api/turnos/cancelar":
            self._cancelar(datos)
            return
        self._json(404, {"error": "No encontrado."})

    def _agregar(self, datos: dict[str, object]) -> None:
        try:
            turno = turno_desde_datos(datos)
            with candado:
                gestor.agregar_turno(turno)
                guardar()
        except (ValueError, OSError, KeyError) as error:
            self._json(400, {"error": str(error)})
            return
        self._json(201, {"turno": turno_a_dict(turno)})

    def _cancelar(self, datos: dict[str, object]) -> None:
        id_turno = str(datos.get("id", "")).strip()
        if not id_turno:
            self._json(400, {"error": "Indicá el id del turno a cancelar."})
            return
        try:
            with candado:
                gestor.cancelar_turno(id_turno)
                guardar()
                turno = next(item for item in gestor.listar_turnos() if item.id == id_turno)
        except (ValueError, OSError) as error:
            self._json(400, {"error": str(error)})
            return
        self._json(200, {"turno": turno_a_dict(turno)})

    def _enviar_index(self) -> None:
        contenido = RUTA_INDEX.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(contenido)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(contenido)

    def _leer_json(self) -> dict[str, object]:
        try:
            longitud = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            raise ValueError("El pedido no tiene un cuerpo válido.") from None
        if longitud <= 0 or longitud > 65_536:
            raise ValueError("El pedido no tiene un cuerpo válido.")
        try:
            datos = json.loads(self.rfile.read(longitud).decode("utf-8"))
        except (UnicodeError, json.JSONDecodeError):
            raise ValueError("El pedido debe ser JSON válido.") from None
        if not isinstance(datos, dict):
            raise ValueError("El pedido debe ser un objeto JSON.")
        return datos

    def _json(self, codigo: int, payload: object) -> None:
        cuerpo = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def log_message(self, formato: str, *args: object) -> None:
        print(f"[web] {self.address_string()} {formato % args}")


def main() -> None:
    cargar_inicial()
    servidor = ThreadingHTTPServer(("127.0.0.1", PUERTO), Manejador)
    print(f"Gestor de turnos en http://127.0.0.1:{PUERTO}")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        servidor.server_close()


if __name__ == "__main__":
    main()
