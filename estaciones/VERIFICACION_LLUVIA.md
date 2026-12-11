# Lluvia pronosticada frente a lluvia medida

Actualizado el 11-12-2026 14:13 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 2814 | 108 | 105 | 615 | +0,6 | 666,0 / 2412,8 |
| AIFS | hasta 48 h | 2738 | 108 | 99 | 613 | +0,5 | 661,3 / 2093,2 |
| AIFS | hasta 72 h | 2683 | 84 | 72 | 551 | +0,5 | 443,9 / 1858,7 |
| GFS | hasta 24 h | 2898 | 108 | 95 | 364 | +0,4 | 666,0 / 1829,6 |
| GFS | hasta 48 h | 2822 | 108 | 93 | 297 | +0,3 | 661,3 / 1599,2 |
| GFS | hasta 72 h | 2766 | 84 | 74 | 260 | +0,3 | 445,5 / 1143,1 |
| IFS | hasta 24 h | 2804 | 108 | 88 | 445 | +0,7 | 666,0 / 2667,5 |
| IFS | hasta 48 h | 2728 | 108 | 89 | 424 | +0,6 | 661,3 / 2319,3 |
| IFS | hasta 72 h | 2683 | 84 | 69 | 412 | +0,6 | 443,9 / 2077,6 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
