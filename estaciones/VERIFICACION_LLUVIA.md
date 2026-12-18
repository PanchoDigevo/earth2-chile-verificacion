# Lluvia pronosticada frente a lluvia medida

Actualizado el 18-12-2026 04:08 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 3110 | 116 | 113 | 677 | +0,6 | 690,8 / 2661,7 |
| AIFS | hasta 48 h | 3038 | 116 | 107 | 683 | +0,6 | 686,1 / 2362,1 |
| AIFS | hasta 72 h | 2983 | 92 | 80 | 632 | +0,6 | 468,7 / 2141,6 |
| GFS | hasta 24 h | 3198 | 116 | 99 | 375 | +0,4 | 690,8 / 1895,5 |
| GFS | hasta 48 h | 3122 | 116 | 95 | 303 | +0,3 | 686,1 / 1655,9 |
| GFS | hasta 72 h | 3066 | 92 | 76 | 277 | +0,2 | 470,3 / 1185,3 |
| IFS | hasta 24 h | 3100 | 116 | 96 | 488 | +0,7 | 690,8 / 2937,1 |
| IFS | hasta 48 h | 3028 | 116 | 96 | 465 | +0,6 | 686,1 / 2559,9 |
| IFS | hasta 72 h | 2980 | 92 | 77 | 464 | +0,7 | 467,7 / 2415,7 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
