# Lluvia pronosticada frente a lluvia medida

Actualizado el 10-12-2026 15:26 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 2734 | 108 | 105 | 574 | +0,6 | 666,0 / 2326,3 |
| AIFS | hasta 48 h | 2698 | 108 | 99 | 580 | +0,5 | 661,3 / 2024,3 |
| AIFS | hasta 72 h | 2647 | 84 | 72 | 532 | +0,5 | 443,9 / 1812,5 |
| GFS | hasta 24 h | 2862 | 108 | 95 | 355 | +0,4 | 666,0 / 1809,5 |
| GFS | hasta 48 h | 2786 | 108 | 93 | 281 | +0,3 | 661,3 / 1542,7 |
| GFS | hasta 72 h | 2730 | 84 | 74 | 246 | +0,2 | 445,5 / 1073,7 |
| IFS | hasta 24 h | 2747 | 108 | 88 | 432 | +0,7 | 666,0 / 2632,5 |
| IFS | hasta 48 h | 2697 | 108 | 89 | 411 | +0,6 | 661,3 / 2285,9 |
| IFS | hasta 72 h | 2651 | 84 | 69 | 405 | +0,6 | 443,9 / 2056,4 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
