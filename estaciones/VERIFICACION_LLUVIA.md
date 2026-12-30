# Lluvia pronosticada frente a lluvia medida

Actualizado el 30-12-2026 12:30 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 3730 | 116 | 113 | 698 | +0,6 | 690,8 / 2772,5 |
| AIFS | hasta 48 h | 3654 | 116 | 107 | 728 | +0,5 | 686,1 / 2475,0 |
| AIFS | hasta 72 h | 3599 | 92 | 80 | 659 | +0,5 | 468,7 / 2237,4 |
| GFS | hasta 24 h | 3814 | 116 | 99 | 375 | +0,3 | 690,8 / 1906,2 |
| GFS | hasta 48 h | 3738 | 116 | 95 | 306 | +0,3 | 686,1 / 1695,9 |
| GFS | hasta 72 h | 3682 | 92 | 76 | 277 | +0,2 | 470,3 / 1199,9 |
| IFS | hasta 24 h | 3720 | 116 | 96 | 504 | +0,6 | 690,8 / 3001,1 |
| IFS | hasta 48 h | 3644 | 116 | 96 | 478 | +0,5 | 686,1 / 2598,7 |
| IFS | hasta 72 h | 3596 | 92 | 77 | 474 | +0,6 | 467,7 / 2456,0 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
