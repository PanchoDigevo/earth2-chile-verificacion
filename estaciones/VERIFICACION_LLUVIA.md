# Lluvia pronosticada frente a lluvia medida

Actualizado el 25-12-2026 17:23 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 3522 | 116 | 113 | 692 | +0,6 | 690,8 / 2746,1 |
| AIFS | hasta 48 h | 3446 | 116 | 107 | 725 | +0,5 | 686,1 / 2454,6 |
| AIFS | hasta 72 h | 3391 | 92 | 80 | 659 | +0,5 | 468,7 / 2224,2 |
| GFS | hasta 24 h | 3606 | 116 | 99 | 375 | +0,3 | 690,8 / 1906,2 |
| GFS | hasta 48 h | 3530 | 116 | 95 | 306 | +0,3 | 686,1 / 1695,3 |
| GFS | hasta 72 h | 3474 | 92 | 76 | 277 | +0,2 | 470,3 / 1199,9 |
| IFS | hasta 24 h | 3508 | 116 | 96 | 501 | +0,7 | 690,8 / 2993,0 |
| IFS | hasta 48 h | 3436 | 116 | 96 | 475 | +0,6 | 686,1 / 2591,5 |
| IFS | hasta 72 h | 3388 | 92 | 77 | 474 | +0,6 | 467,7 / 2453,0 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
