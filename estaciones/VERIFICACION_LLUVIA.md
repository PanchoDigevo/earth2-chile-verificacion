# Lluvia pronosticada frente a lluvia medida

Actualizado el 08-12-2026 11:24 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 2670 | 108 | 105 | 562 | +0,6 | 666,0 / 2301,8 |
| AIFS | hasta 48 h | 2594 | 108 | 99 | 559 | +0,5 | 661,3 / 1978,6 |
| AIFS | hasta 72 h | 2539 | 84 | 72 | 508 | +0,5 | 443,9 / 1770,7 |
| GFS | hasta 24 h | 2754 | 108 | 95 | 343 | +0,4 | 666,0 / 1769,0 |
| GFS | hasta 48 h | 2678 | 108 | 93 | 269 | +0,3 | 661,3 / 1506,1 |
| GFS | hasta 72 h | 2622 | 84 | 74 | 240 | +0,2 | 445,5 / 1052,4 |
| IFS | hasta 24 h | 2670 | 108 | 88 | 415 | +0,7 | 666,0 / 2591,3 |
| IFS | hasta 48 h | 2597 | 108 | 89 | 394 | +0,6 | 661,3 / 2226,3 |
| IFS | hasta 72 h | 2543 | 84 | 69 | 398 | +0,6 | 443,9 / 2029,3 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
