# Gestor de Turnos

Aplicación de consola en Python para reservar turnos de un recurso, como una cancha de tenis o pádel o un sillón de barbería. Evita que dos turnos activos se superpongan en la misma fecha y el mismo recurso.

No usa dependencias externas: solo la biblioteca estándar de Python 3.10 o superior.

## Funcionalidades

- Agregar un turno con cliente, recurso, fecha, hora de inicio, duración y estado.
- Rechazar una duración que no sea un entero de minutos mayor que cero.
- Rechazar un turno que se pise con otro activo del mismo recurso y la misma fecha. Dos turnos que se tocan en el límite sí se aceptan.
- Listar todos los turnos, incluidos los cancelados.
- Cancelar un turno por id y liberar ese horario.
- Guardar y cargar los turnos en `data/turnos.json`. El menú carga el archivo al iniciar, si existe, y guarda después de cada cambio y al salir.

## Estructura

```text
gestor-turnos/
├── main.py                 # menú de consola
├── data/
│   └── turnos.json         # se crea al guardar
├── src/
│   ├── models.py           # clase Turno
│   ├── gestor.py           # clase GestorTurnos
│   └── persistencia.py     # guardar y cargar JSON
└── tests/
    ├── test_gestor.py
    └── test_persistencia.py
```

## Cómo ejecutarlo

Desde la raíz del proyecto:

```bash
python main.py
```

El menú ofrece cuatro opciones: agregar turno, listar turnos, cancelar turno por id y salir.

## Cómo correr los tests

Desde la raíz del proyecto:

```bash
python -m unittest discover -s tests
```

## Interfaz web

También incluye una interfaz web minimalista sin dependencias externas:

```powershell
python web/app.py
```

Después abrí `http://localhost:8000` en el navegador para listar turnos (con filtro por fecha o recurso), agregar nuevos y cancelar por id.

## Integración con n8n (Agente de IA)

El proyecto incluye un agente en n8n (`n8n/Agente Gestor de Turnos.json`) conectado a la API local (`http://127.0.0.1:8000`) mediante tres herramientas HTTP:

- **`listar_turnos`** (`GET /api/turnos`): consulta turnos y verifica disponibilidad.
- **`crear_turno`** (`POST /api/turnos`): crea reservas (`id`, `cliente`, `recurso`, `fecha`, `hora_inicio`, `duracion_min`).
- **`cancelar_turno`** (`POST /api/turnos/cancelar`): cancela turnos por `id`.

### Uso
1. Iniciar el servidor local en Python.
2. Importar el JSON de `n8n/` en n8n y configurar las credenciales de Google Gemini.
3. Interactuar desde el chat del workflow.