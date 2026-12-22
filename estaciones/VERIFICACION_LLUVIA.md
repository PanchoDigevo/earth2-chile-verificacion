# Lluvia pronosticada frente a lluvia medida

Actualizado el 22-12-2026 10:10 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 3362 | 116 | 113 | 686 | +0,6 | 690,8 / 2716,4 |
| AIFS | hasta 48 h | 3286 | 116 | 107 | 710 | +0,5 | 686,1 / 2418,3 |
| AIFS | hasta 72 h | 3231 | 92 | 80 | 656 | +0,5 | 468,7 / 2195,7 |
| GFS | hasta 24 h | 3446 | 116 | 99 | 375 | +0,4 | 690,8 / 1905,2 |
| GFS | hasta 48 h | 3370 | 116 | 95 | 303 | +0,3 | 686,1 / 1679,0 |
| GFS | hasta 72 h | 3314 | 92 | 76 | 277 | +0,2 | 470,3 / 1198,4 |
| IFS | hasta 24 h | 3348 | 116 | 96 | 501 | +0,7 | 690,8 / 2991,4 |
| IFS | hasta 48 h | 3276 | 116 | 96 | 475 | +0,6 | 686,1 / 2586,1 |
| IFS | hasta 72 h | 3228 | 92 | 77 | 471 | +0,6 | 467,7 / 2446,2 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
