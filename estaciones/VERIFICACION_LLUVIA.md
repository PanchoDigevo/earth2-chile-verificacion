# Lluvia pronosticada frente a lluvia medida

Actualizado el 18-12-2026 23:34 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 3162 | 116 | 113 | 686 | +0,6 | 690,8 / 2702,0 |
| AIFS | hasta 48 h | 3086 | 116 | 107 | 707 | +0,6 | 686,1 / 2400,9 |
| AIFS | hasta 72 h | 3031 | 92 | 80 | 656 | +0,6 | 468,7 / 2182,4 |
| GFS | hasta 24 h | 3246 | 116 | 99 | 375 | +0,4 | 690,8 / 1902,2 |
| GFS | hasta 48 h | 3170 | 116 | 95 | 303 | +0,3 | 686,1 / 1668,0 |
| GFS | hasta 72 h | 3114 | 92 | 76 | 277 | +0,2 | 470,3 / 1194,1 |
| IFS | hasta 24 h | 3152 | 116 | 96 | 501 | +0,7 | 690,8 / 2987,7 |
| IFS | hasta 48 h | 3076 | 116 | 96 | 474 | +0,6 | 686,1 / 2582,0 |
| IFS | hasta 72 h | 3028 | 92 | 77 | 467 | +0,6 | 467,7 / 2433,2 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
