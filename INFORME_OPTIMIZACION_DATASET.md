# Informe de optimización del dataset

## Cantidades verificadas

- Archivos Parquet examinados: 2,228
- Filas etiquetadas leídas: 72,558,918
- Filas seleccionadas: 20,000
- Reducción: 99.97%
- Grupos en la muestra: 489
- Pozos reales identificados por nombre de archivo: 40

## Clases conservadas en la muestra

| Etiqueta `class` | Observaciones |
|---:|---:|
| 0 | 10277 |
| 1 | 124 |
| 2 | 27 |
| 3 | 954 |
| 4 | 3087 |
| 5 | 450 |
| 6 | 221 |
| 7 | 9 |
| 8 | 73 |
| 9 | 153 |
| 101 | 361 |
| 102 | 38 |
| 105 | 2648 |
| 106 | 866 |
| 107 | 127 |
| 108 | 362 |
| 109 | 223 |

## Fuentes observadas en la muestra

| Origen inferido del nombre | Observaciones |
|---|---:|
| DRAWN | 180 |
| POZO_REAL | 10019 |
| SIMULATED | 9801 |

## Variables candidatas

- **P-ANULAR**: presente=True; faltantes=69.48% (sobre filas leídas)
- **P-PDG**: presente=True; faltantes=9.45% (sobre filas leídas)
- **P-TPT**: presente=True; faltantes=6.62% (sobre filas leídas)
- **P-MON-CKP**: presente=True; faltantes=7.79% (sobre filas leídas)
- **QGL**: presente=True; faltantes=68.35% (sobre filas leídas)
- **T-TPT**: presente=True; faltantes=13.72% (sobre filas leídas)
- **T-PDG**: presente=True; faltantes=74.10% (sobre filas leídas)

## Criterio y limitaciones

Se leyeron los Parquet de uno en uno. Las instancias se recorrieron de forma intercalada por carpeta de evento y origen. Dentro de cada archivo se conserva un punto medio del tramo contiguo más largo de cada clase observada, y se completa la cuota con posiciones espaciadas temporalmente. Esto mejora la posibilidad de conservar clases transitorias, pero no demuestra representatividad estadística ni garantiza que todas las clases sobrevivan a una cuota pequeña. El origen se infiere del nombre de archivo siguiendo la convención oficial. Inspeccione `reports/results/audit.json` para el detalle por instancia.
