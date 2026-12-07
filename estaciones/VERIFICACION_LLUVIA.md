# Lluvia pronosticada frente a lluvia medida

Actualizado el 07-12-2026 14:41 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 2618 | 108 | 105 | 547 | +0,6 | 666,0 / 2276,0 |
| AIFS | hasta 48 h | 2542 | 108 | 99 | 547 | +0,5 | 661,3 / 1957,0 |
| AIFS | hasta 72 h | 2487 | 84 | 72 | 499 | +0,5 | 443,9 / 1750,2 |
| GFS | hasta 24 h | 2702 | 108 | 95 | 343 | +0,4 | 666,0 / 1758,4 |
| GFS | hasta 48 h | 2626 | 108 | 93 | 269 | +0,3 | 661,3 / 1499,8 |
| GFS | hasta 72 h | 2570 | 84 | 74 | 240 | +0,2 | 445,5 / 1049,7 |
| IFS | hasta 24 h | 2618 | 108 | 88 | 415 | +0,7 | 666,0 / 2585,5 |
| IFS | hasta 48 h | 2545 | 108 | 89 | 391 | +0,6 | 661,3 / 2217,6 |
| IFS | hasta 72 h | 2491 | 84 | 69 | 395 | +0,6 | 443,9 / 2023,5 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
