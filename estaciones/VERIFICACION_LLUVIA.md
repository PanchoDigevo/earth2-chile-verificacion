# Lluvia pronosticada frente a lluvia medida

Actualizado el 11-12-2026 09:17 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 2802 | 108 | 105 | 606 | +0,6 | 666,0 / 2394,2 |
| AIFS | hasta 48 h | 2726 | 108 | 99 | 601 | +0,5 | 661,3 / 2070,7 |
| AIFS | hasta 72 h | 2671 | 84 | 72 | 545 | +0,5 | 443,9 / 1847,0 |
| GFS | hasta 24 h | 2886 | 108 | 95 | 364 | +0,4 | 666,0 / 1823,3 |
| GFS | hasta 48 h | 2810 | 108 | 93 | 294 | +0,3 | 661,3 / 1592,9 |
| GFS | hasta 72 h | 2754 | 84 | 74 | 260 | +0,3 | 445,5 / 1141,6 |
| IFS | hasta 24 h | 2791 | 108 | 88 | 445 | +0,7 | 666,0 / 2665,9 |
| IFS | hasta 48 h | 2716 | 108 | 89 | 421 | +0,6 | 661,3 / 2313,0 |
| IFS | hasta 72 h | 2674 | 84 | 69 | 412 | +0,6 | 443,9 / 2077,6 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
