# Lluvia pronosticada frente a lluvia medida

Actualizado el 15-12-2026 14:29 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 2962 | 116 | 113 | 665 | +0,7 | 690,8 / 2617,6 |
| AIFS | hasta 48 h | 2886 | 116 | 107 | 665 | +0,6 | 686,1 / 2306,4 |
| AIFS | hasta 72 h | 2831 | 92 | 80 | 605 | +0,6 | 468,7 / 2082,3 |
| GFS | hasta 24 h | 3046 | 116 | 99 | 375 | +0,4 | 690,8 / 1892,2 |
| GFS | hasta 48 h | 2970 | 116 | 95 | 303 | +0,3 | 686,1 / 1648,9 |
| GFS | hasta 72 h | 2914 | 92 | 76 | 274 | +0,2 | 470,3 / 1177,6 |
| IFS | hasta 24 h | 2952 | 116 | 96 | 486 | +0,8 | 690,8 / 2929,9 |
| IFS | hasta 48 h | 2876 | 116 | 96 | 464 | +0,6 | 686,1 / 2552,2 |
| IFS | hasta 72 h | 2828 | 92 | 77 | 449 | +0,7 | 467,7 / 2386,5 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
