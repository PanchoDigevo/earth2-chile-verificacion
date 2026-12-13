# Lluvia pronosticada frente a lluvia medida

Actualizado el 13-12-2026 12:49 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 2858 | 116 | 113 | 648 | +0,7 | 690,8 / 2552,0 |
| AIFS | hasta 48 h | 2782 | 116 | 107 | 645 | +0,6 | 686,1 / 2232,8 |
| AIFS | hasta 72 h | 2727 | 92 | 80 | 585 | +0,6 | 468,7 / 1982,3 |
| GFS | hasta 24 h | 2942 | 116 | 99 | 375 | +0,4 | 690,8 / 1880,7 |
| GFS | hasta 48 h | 2866 | 116 | 95 | 301 | +0,3 | 686,1 / 1636,0 |
| GFS | hasta 72 h | 2810 | 92 | 76 | 271 | +0,2 | 470,3 / 1168,9 |
| IFS | hasta 24 h | 2848 | 116 | 96 | 469 | +0,8 | 690,8 / 2837,4 |
| IFS | hasta 48 h | 2772 | 116 | 96 | 448 | +0,7 | 686,1 / 2488,1 |
| IFS | hasta 72 h | 2724 | 92 | 77 | 430 | +0,7 | 467,7 / 2246,5 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
