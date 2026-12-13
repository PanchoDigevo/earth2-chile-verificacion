# Lluvia pronosticada frente a lluvia medida

Actualizado el 13-12-2026 16:35 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 2862 | 116 | 113 | 652 | +0,7 | 690,8 / 2570,2 |
| AIFS | hasta 48 h | 2786 | 116 | 107 | 649 | +0,6 | 686,1 / 2247,8 |
| AIFS | hasta 72 h | 2731 | 92 | 80 | 589 | +0,6 | 468,7 / 1998,6 |
| GFS | hasta 24 h | 2946 | 116 | 99 | 375 | +0,4 | 690,8 / 1883,4 |
| GFS | hasta 48 h | 2870 | 116 | 95 | 303 | +0,3 | 686,1 / 1640,2 |
| GFS | hasta 72 h | 2814 | 92 | 76 | 271 | +0,2 | 470,3 / 1169,7 |
| IFS | hasta 24 h | 2851 | 116 | 96 | 472 | +0,8 | 690,8 / 2845,7 |
| IFS | hasta 48 h | 2776 | 116 | 96 | 452 | +0,7 | 686,1 / 2500,4 |
| IFS | hasta 72 h | 2728 | 92 | 77 | 434 | +0,7 | 467,7 / 2283,4 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
