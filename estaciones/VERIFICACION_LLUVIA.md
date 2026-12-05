# Lluvia pronosticada frente a lluvia medida

Actualizado el 05-12-2026 18:12 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 2534 | 108 | 105 | 535 | +0,6 | 666,0 / 2254,4 |
| AIFS | hasta 48 h | 2458 | 108 | 99 | 535 | +0,5 | 661,3 / 1928,3 |
| AIFS | hasta 72 h | 2411 | 84 | 72 | 490 | +0,5 | 443,9 / 1728,1 |
| GFS | hasta 24 h | 2618 | 108 | 95 | 343 | +0,4 | 666,0 / 1754,5 |
| GFS | hasta 48 h | 2542 | 108 | 93 | 269 | +0,3 | 661,3 / 1492,6 |
| GFS | hasta 72 h | 2486 | 84 | 74 | 228 | +0,2 | 445,5 / 1036,2 |
| IFS | hasta 24 h | 2533 | 108 | 88 | 415 | +0,8 | 666,0 / 2573,5 |
| IFS | hasta 48 h | 2461 | 108 | 89 | 379 | +0,6 | 661,3 / 2196,6 |
| IFS | hasta 72 h | 2427 | 84 | 69 | 389 | +0,6 | 443,9 / 2009,1 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
