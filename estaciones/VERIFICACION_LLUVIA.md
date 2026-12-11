# Lluvia pronosticada frente a lluvia medida

Actualizado el 11-12-2026 15:30 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 2817 | 108 | 105 | 618 | +0,6 | 666,3 / 2420,3 |
| AIFS | hasta 48 h | 2742 | 108 | 99 | 617 | +0,5 | 661,7 / 2103,2 |
| AIFS | hasta 72 h | 2687 | 84 | 72 | 555 | +0,5 | 444,3 / 1866,9 |
| GFS | hasta 24 h | 2902 | 108 | 95 | 364 | +0,4 | 666,4 / 1829,9 |
| GFS | hasta 48 h | 2826 | 108 | 93 | 297 | +0,3 | 661,7 / 1599,5 |
| GFS | hasta 72 h | 2770 | 84 | 74 | 260 | +0,3 | 445,9 / 1143,9 |
| IFS | hasta 24 h | 2807 | 108 | 88 | 447 | +0,7 | 666,3 / 2673,2 |
| IFS | hasta 48 h | 2732 | 108 | 89 | 428 | +0,6 | 661,7 / 2334,6 |
| IFS | hasta 72 h | 2686 | 84 | 69 | 415 | +0,6 | 444,2 / 2091,0 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
