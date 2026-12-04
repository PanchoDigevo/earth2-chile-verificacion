# Lluvia pronosticada frente a lluvia medida

Actualizado el 04-12-2026 13:45 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 2466 | 108 | 105 | 532 | +0,6 | 666,0 / 2230,6 |
| AIFS | hasta 48 h | 2415 | 108 | 99 | 535 | +0,5 | 661,3 / 1912,2 |
| AIFS | hasta 72 h | 2356 | 84 | 72 | 490 | +0,5 | 443,9 / 1712,2 |
| GFS | hasta 24 h | 2562 | 108 | 95 | 331 | +0,4 | 666,0 / 1731,9 |
| GFS | hasta 48 h | 2486 | 108 | 93 | 269 | +0,3 | 661,3 / 1485,2 |
| GFS | hasta 72 h | 2430 | 84 | 74 | 228 | +0,2 | 445,5 / 1032,1 |
| IFS | hasta 24 h | 2470 | 108 | 88 | 412 | +0,8 | 666,0 / 2563,4 |
| IFS | hasta 48 h | 2428 | 108 | 89 | 376 | +0,6 | 661,3 / 2188,8 |
| IFS | hasta 72 h | 2372 | 84 | 69 | 389 | +0,7 | 443,9 / 2001,1 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
