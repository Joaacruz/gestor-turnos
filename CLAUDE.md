# Gestor de Turnos (MVP)

Sistema simple en Python para gestionar turnos (ej. canchas de tenis/pádel o barbería) y evitar superposiciones de horarios.

## Stack y entorno
- Lenguaje: Python 3
- Paradigma: Programación Orientada a Objetos (clases claras, encapsulamiento)
- Tests: `unittest` o `pytest`
- Persistencia inicial: archivos JSON o CSV locales (sin base de datos externa todavía)

## Convenciones de código
- Nombres de variables, métodos y clases en español claro (ej. `Turno`, `GestorTurnos`, `agregar_turno`).
- Usar type hints en funciones y métodos.
- No instalar librerías externas sin confirmar antes.
- Cambios chicos y enfocados: resolver una tarea por vez.

## Flujo de trabajo con Git
- Nunca trabajar directo en `main` para features nuevas; usar ramas (`feat/...`, `fix/...`).
- Commits chicos y descriptivos.
- Antes de aceptar cualquier cambio, explicar brevemente qué hace.