# Lluvia pronosticada frente a lluvia medida

Actualizado el 12-12-2026 15:37 (hora de Chile) por `estaciones/verificar_lluvia.py`. Bloques de 6 h del seguimiento
horario (`hindcast/seguimiento/pronosticos.csv`) comparados con la estación DMC más cercana bajo 1.500 m
(mensajes SYNOP, `estaciones/datos/synop/`). Un bloque cuenta como lluvioso desde 1 mm en 6 h.

Estación usada para cada punto:

- Quebrada de Apoquindo (San Carlos de Apoquindo): Aguas Andinas (La Florida) (670 m), a 17 km
- Quebrada de Ramón: Aguas Andinas (La Florida) (670 m), a 13 km
- Santiago (Pudahuel): Pudahuel (aeropuerto) (482 m), a 1 km
- Tobalaba (Las Condes): Aguas Andinas (La Florida) (670 m), a 10 km

| Modelo | Plazo | Bloques | Bloques con lluvia medida | Avisados por el modelo | Falsas alarmas | Error medio (mm) | Lluvia medida / pronosticada |
|---|---|---|---|---|---|---|---|
| AIFS | hasta 24 h | 2834 | 112 | 109 | 631 | +0,6 | 674,0 / 2474,8 |
| AIFS | hasta 48 h | 2758 | 112 | 103 | 629 | +0,5 | 669,3 / 2162,2 |
| AIFS | hasta 72 h | 2703 | 88 | 76 | 567 | +0,5 | 451,9 / 1921,5 |
| GFS | hasta 24 h | 2918 | 112 | 95 | 370 | +0,4 | 674,0 / 1864,0 |
| GFS | hasta 48 h | 2842 | 112 | 93 | 301 | +0,3 | 669,3 / 1621,3 |
| GFS | hasta 72 h | 2786 | 88 | 74 | 268 | +0,3 | 453,5 / 1160,8 |
| IFS | hasta 24 h | 2823 | 111 | 91 | 458 | +0,7 | 673,0 / 2735,4 |
| IFS | hasta 48 h | 2748 | 112 | 92 | 438 | +0,6 | 669,3 / 2412,0 |
| IFS | hasta 72 h | 2700 | 88 | 73 | 424 | +0,6 | 450,9 / 2190,0 |

Los pluviómetros miden un punto; el modelo, el promedio de una celda de unos 25 km. Datos de estación provisorios,
sin control de calidad. No es un aviso: las alertas oficiales son de la DMC y SENAPRED.
