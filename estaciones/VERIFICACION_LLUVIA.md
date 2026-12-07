# Lluvia pronosticada frente a lluvia medida

Actualizado el 07-12-2026 15:46 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 2634 | 108 | 105 | 550 | +0,6 | 666,0 / 2287,1 |
| AIFS | hasta 48 h | 2558 | 108 | 99 | 547 | +0,5 | 661,3 / 1965,7 |
| AIFS | hasta 72 h | 2503 | 84 | 72 | 499 | +0,5 | 443,9 / 1758,1 |
| GFS | hasta 24 h | 2718 | 108 | 95 | 343 | +0,4 | 666,0 / 1761,1 |
| GFS | hasta 48 h | 2642 | 108 | 93 | 269 | +0,3 | 661,3 / 1501,3 |
| GFS | hasta 72 h | 2586 | 84 | 74 | 240 | +0,2 | 445,5 / 1050,9 |
| IFS | hasta 24 h | 2630 | 108 | 88 | 415 | +0,7 | 666,0 / 2585,8 |
| IFS | hasta 48 h | 2561 | 108 | 89 | 394 | +0,6 | 661,3 / 2223,6 |
| IFS | hasta 72 h | 2507 | 84 | 69 | 395 | +0,6 | 443,9 / 2024,2 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
