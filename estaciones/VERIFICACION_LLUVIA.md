# Lluvia pronosticada frente a lluvia medida

Actualizado el 24-12-2026 05:29 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 3462 | 116 | 113 | 692 | +0,6 | 690,8 / 2739,5 |
| AIFS | hasta 48 h | 3386 | 116 | 107 | 725 | +0,5 | 686,1 / 2447,7 |
| AIFS | hasta 72 h | 3331 | 92 | 80 | 659 | +0,5 | 468,7 / 2218,8 |
| GFS | hasta 24 h | 3546 | 116 | 99 | 375 | +0,3 | 690,8 / 1906,2 |
| GFS | hasta 48 h | 3470 | 116 | 95 | 306 | +0,3 | 686,1 / 1695,3 |
| GFS | hasta 72 h | 3414 | 92 | 76 | 277 | +0,2 | 470,3 / 1199,9 |
| IFS | hasta 24 h | 3448 | 116 | 96 | 501 | +0,7 | 690,8 / 2992,1 |
| IFS | hasta 48 h | 3376 | 116 | 96 | 475 | +0,6 | 686,1 / 2589,1 |
| IFS | hasta 72 h | 3328 | 92 | 77 | 474 | +0,6 | 467,7 / 2451,5 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
