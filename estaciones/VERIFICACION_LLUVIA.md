# Lluvia pronosticada frente a lluvia medida

Actualizado el 18-12-2026 00:14 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 3097 | 116 | 113 | 677 | +0,6 | 690,8 / 2661,7 |
| AIFS | hasta 48 h | 3022 | 116 | 107 | 680 | +0,6 | 686,1 / 2354,2 |
| AIFS | hasta 72 h | 2967 | 92 | 80 | 623 | +0,6 | 468,7 / 2128,7 |
| GFS | hasta 24 h | 3182 | 116 | 99 | 375 | +0,4 | 690,8 / 1895,2 |
| GFS | hasta 48 h | 3106 | 116 | 95 | 303 | +0,3 | 686,1 / 1654,1 |
| GFS | hasta 72 h | 3050 | 92 | 76 | 274 | +0,2 | 470,3 / 1178,4 |
| IFS | hasta 24 h | 3082 | 116 | 96 | 488 | +0,7 | 690,8 / 2935,9 |
| IFS | hasta 48 h | 3012 | 116 | 96 | 465 | +0,6 | 686,1 / 2558,3 |
| IFS | hasta 72 h | 2964 | 92 | 77 | 460 | +0,7 | 467,7 / 2406,8 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
