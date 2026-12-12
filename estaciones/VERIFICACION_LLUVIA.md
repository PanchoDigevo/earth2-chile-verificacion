# Lluvia pronosticada frente a lluvia medida

Actualizado el 12-12-2026 08:27 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 2826 | 108 | 105 | 627 | +0,6 | 670,0 / 2446,9 |
| AIFS | hasta 48 h | 2750 | 108 | 99 | 625 | +0,5 | 665,3 / 2130,0 |
| AIFS | hasta 72 h | 2695 | 84 | 72 | 563 | +0,5 | 447,9 / 1893,7 |
| GFS | hasta 24 h | 2910 | 108 | 95 | 370 | +0,4 | 670,0 / 1862,4 |
| GFS | hasta 48 h | 2834 | 108 | 93 | 300 | +0,3 | 665,3 / 1618,2 |
| GFS | hasta 72 h | 2778 | 84 | 74 | 267 | +0,3 | 449,5 / 1157,5 |
| IFS | hasta 24 h | 2816 | 108 | 88 | 456 | +0,7 | 670,0 / 2727,0 |
| IFS | hasta 48 h | 2740 | 108 | 89 | 436 | +0,6 | 665,3 / 2392,4 |
| IFS | hasta 72 h | 2692 | 84 | 69 | 421 | +0,6 | 446,9 / 2169,2 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
