# Lluvia pronosticada frente a lluvia medida

Actualizado el 13-12-2026 01:23 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 2838 | 116 | 113 | 631 | +0,6 | 690,0 / 2524,2 |
| AIFS | hasta 48 h | 2762 | 116 | 107 | 629 | +0,6 | 685,3 / 2204,8 |
| AIFS | hasta 72 h | 2707 | 92 | 80 | 567 | +0,6 | 467,9 / 1958,3 |
| GFS | hasta 24 h | 2922 | 116 | 99 | 370 | +0,4 | 690,0 / 1869,0 |
| GFS | hasta 48 h | 2846 | 116 | 95 | 301 | +0,3 | 685,3 / 1625,6 |
| GFS | hasta 72 h | 2790 | 92 | 76 | 268 | +0,2 | 469,5 / 1163,5 |
| IFS | hasta 24 h | 2828 | 116 | 96 | 458 | +0,7 | 690,0 / 2784,3 |
| IFS | hasta 48 h | 2752 | 116 | 96 | 438 | +0,6 | 685,3 / 2455,3 |
| IFS | hasta 72 h | 2704 | 92 | 77 | 424 | +0,6 | 466,9 / 2222,0 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
