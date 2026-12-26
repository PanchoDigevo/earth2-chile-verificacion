# Lluvia pronosticada frente a lluvia medida

Actualizado el 26-12-2026 08:42 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 3554 | 116 | 113 | 692 | +0,6 | 690,8 / 2752,7 |
| AIFS | hasta 48 h | 3478 | 116 | 107 | 725 | +0,5 | 686,1 / 2460,0 |
| AIFS | hasta 72 h | 3423 | 92 | 80 | 659 | +0,5 | 468,7 / 2225,4 |
| GFS | hasta 24 h | 3638 | 116 | 99 | 375 | +0,3 | 690,8 / 1906,2 |
| GFS | hasta 48 h | 3562 | 116 | 95 | 306 | +0,3 | 686,1 / 1695,3 |
| GFS | hasta 72 h | 3506 | 92 | 76 | 277 | +0,2 | 470,3 / 1199,9 |
| IFS | hasta 24 h | 3540 | 116 | 96 | 504 | +0,7 | 690,8 / 2999,3 |
| IFS | hasta 48 h | 3468 | 116 | 96 | 478 | +0,6 | 686,1 / 2598,1 |
| IFS | hasta 72 h | 3420 | 92 | 77 | 474 | +0,6 | 467,7 / 2455,4 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
