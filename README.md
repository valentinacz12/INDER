# INDER
horario, a partir del dataset abierto de oferta institucional.
# Canas al Aire por comuna

Tablero de la oferta de **Canas al Aire** (INDER Medellín): cuántos grupos hay por comuna y cuántos tienen horario registrado.

**Decisión que apoya:** dónde abrir o reasignar grupos. Usuario (supuesto): la coordinación de la estrategia.

## Archivos
| Archivo | Qué es |
|---|---|
| `index.html` | Dashboard. Lee la API al abrirlo; si falla, muestra una muestra parcial |
| `actualizar.py` | Descarga todo y regenera el CSV y el Excel |
| `oferta_canas.xlsx` | Resumen con fórmulas y gráfico, datos y notas |
| `data/oferta_canas.csv` | Filas procesadas, con su motivo de revisión |
| `flujo_canas.ipynb` | Flujo paso a paso con controles (Colab) |

## Uso
```bash
pip install requests openpyxl
python actualizar.py
```
Dashboard: abre `index.html`, o publícalo con GitHub Pages (*Settings › Pages › Deploy from a branch*).

## Reglas de datos
- Fuente: <https://www.datos.gov.co/resource/kvs2-zsr7.json>. Una fila es una oferta; clave `id`.
- Estrategia `CANAS AL AIRE`, vigencia 2024 según `fecha_inicial`.
- Van a revisión: varias comunas o comuna desconocida, estado o fechas inválidas, horario fuera de 05:00–22:00 y los ids 370–375 (posibles copias).
- No se guardan nombres de formadores ni gestores. Las coordenadas no se usan.

## Estado de los datos versionados
El CSV y el Excel incluidos son una **muestra parcial** (149 ofertas, ids 67 a 450, 10-12-2026): 137 válidas, 41 con horario (30 %), 122 sesiones semanales y ninguna activa. No representan el total de la ciudad. Ejecuta `actualizar.py` antes de sacar conclusiones.

Prueba de aceptación (ids 309, 315, 316, 322, 324, 325, 329, 331): 7 válidas, 1 en revisión, 4 con horario, 12 sesiones.

## Pendientes
- Frecuencia de actualización de la fuente.
- Significado exacto de «Inactivo».
- Tratamiento de ofertas en varias sedes.
