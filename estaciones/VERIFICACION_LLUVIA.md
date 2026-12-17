# Lluvia pronosticada frente a lluvia medida

Actualizado el 17-12-2026 15:58 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 3094 | 116 | 113 | 677 | +0,6 | 690,8 / 2661,3 |
| AIFS | hasta 48 h | 3018 | 116 | 107 | 680 | +0,6 | 686,1 / 2352,3 |
| AIFS | hasta 72 h | 2963 | 92 | 80 | 623 | +0,6 | 468,7 / 2125,3 |
| GFS | hasta 24 h | 3178 | 116 | 99 | 375 | +0,4 | 690,8 / 1894,9 |
| GFS | hasta 48 h | 3102 | 116 | 95 | 303 | +0,3 | 686,1 / 1654,0 |
| GFS | hasta 72 h | 3046 | 92 | 76 | 274 | +0,2 | 470,3 / 1178,2 |
| IFS | hasta 24 h | 3080 | 116 | 96 | 487 | +0,7 | 690,8 / 2934,4 |
| IFS | hasta 48 h | 3008 | 116 | 96 | 464 | +0,6 | 686,1 / 2556,2 |
| IFS | hasta 72 h | 2960 | 92 | 77 | 458 | +0,7 | 467,7 / 2404,0 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
