# Lluvia pronosticada frente a lluvia medida

Actualizado el 11-12-2026 05:36 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 2798 | 108 | 105 | 604 | +0,6 | 666,0 / 2391,2 |
| AIFS | hasta 48 h | 2722 | 108 | 99 | 597 | +0,5 | 661,3 / 2066,2 |
| AIFS | hasta 72 h | 2667 | 84 | 72 | 544 | +0,5 | 443,9 / 1844,8 |
| GFS | hasta 24 h | 2882 | 108 | 95 | 364 | +0,4 | 666,0 / 1823,3 |
| GFS | hasta 48 h | 2806 | 108 | 93 | 294 | +0,3 | 661,3 / 1592,9 |
| GFS | hasta 72 h | 2750 | 84 | 74 | 260 | +0,3 | 445,5 / 1141,6 |
| IFS | hasta 24 h | 2787 | 108 | 88 | 444 | +0,7 | 666,0 / 2662,5 |
| IFS | hasta 48 h | 2712 | 108 | 89 | 418 | +0,6 | 661,3 / 2308,9 |
| IFS | hasta 72 h | 2671 | 84 | 69 | 412 | +0,6 | 443,9 / 2077,6 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
