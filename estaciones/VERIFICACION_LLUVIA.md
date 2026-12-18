# Lluvia pronosticada frente a lluvia medida

Actualizado el 18-12-2026 15:02 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 3130 | 116 | 113 | 677 | +0,6 | 690,8 / 2672,2 |
| AIFS | hasta 48 h | 3054 | 116 | 107 | 683 | +0,5 | 686,1 / 2364,2 |
| AIFS | hasta 72 h | 2999 | 92 | 80 | 632 | +0,6 | 468,7 / 2148,5 |
| GFS | hasta 24 h | 3214 | 116 | 99 | 375 | +0,4 | 690,8 / 1898,3 |
| GFS | hasta 48 h | 3138 | 116 | 95 | 303 | +0,3 | 686,1 / 1659,6 |
| GFS | hasta 72 h | 3082 | 92 | 76 | 277 | +0,2 | 470,3 / 1189,7 |
| IFS | hasta 24 h | 3120 | 116 | 96 | 493 | +0,7 | 690,8 / 2948,2 |
| IFS | hasta 48 h | 3044 | 116 | 96 | 465 | +0,6 | 686,1 / 2561,0 |
| IFS | hasta 72 h | 2996 | 92 | 77 | 464 | +0,7 | 467,7 / 2416,0 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
