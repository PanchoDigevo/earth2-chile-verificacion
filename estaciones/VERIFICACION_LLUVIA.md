# Lluvia pronosticada frente a lluvia medida

Actualizado el 13-12-2026 22:43 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 2878 | 116 | 113 | 665 | +0,7 | 690,8 / 2616,1 |
| AIFS | hasta 48 h | 2802 | 116 | 107 | 665 | +0,6 | 686,1 / 2304,6 |
| AIFS | hasta 72 h | 2747 | 92 | 80 | 605 | +0,6 | 468,7 / 2081,1 |
| GFS | hasta 24 h | 2962 | 116 | 99 | 375 | +0,4 | 690,8 / 1892,2 |
| GFS | hasta 48 h | 2886 | 116 | 95 | 303 | +0,3 | 686,1 / 1648,6 |
| GFS | hasta 72 h | 2830 | 92 | 76 | 274 | +0,2 | 470,3 / 1177,3 |
| IFS | hasta 24 h | 2868 | 116 | 96 | 486 | +0,8 | 690,8 / 2929,6 |
| IFS | hasta 48 h | 2792 | 116 | 96 | 464 | +0,7 | 686,1 / 2552,1 |
| IFS | hasta 72 h | 2744 | 92 | 77 | 449 | +0,7 | 467,7 / 2385,6 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
