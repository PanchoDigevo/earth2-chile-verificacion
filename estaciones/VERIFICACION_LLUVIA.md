# Lluvia pronosticada frente a lluvia medida

Actualizado el 11-12-2026 22:27 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 2822 | 108 | 105 | 623 | +0,6 | 668,8 / 2430,6 |
| AIFS | hasta 48 h | 2746 | 108 | 99 | 621 | +0,5 | 664,1 / 2117,6 |
| AIFS | hasta 72 h | 2691 | 84 | 72 | 559 | +0,5 | 446,7 / 1882,1 |
| GFS | hasta 24 h | 2906 | 108 | 95 | 366 | +0,4 | 668,8 / 1832,9 |
| GFS | hasta 48 h | 2830 | 108 | 93 | 297 | +0,3 | 664,1 / 1600,8 |
| GFS | hasta 72 h | 2774 | 84 | 74 | 263 | +0,3 | 448,3 / 1149,0 |
| IFS | hasta 24 h | 2811 | 108 | 88 | 451 | +0,7 | 668,2 / 2694,6 |
| IFS | hasta 48 h | 2736 | 108 | 89 | 432 | +0,6 | 664,1 / 2364,4 |
| IFS | hasta 72 h | 2689 | 84 | 69 | 418 | +0,6 | 446,0 / 2155,7 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
