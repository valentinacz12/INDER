# 🏃 Oferta institucional del INDER Medellín

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-SQL-FFF000?logo=duckdb&logoColor=black)
![Datos](https://img.shields.io/badge/datos-datos.gov.co-6DB33F)
![Estado](https://img.shields.io/badge/flujo-detenido%20en%20C2-orange)

Flujo de datos de **extracción → limpieza → modelo en estrella → controles → publicación** sobre la oferta deportiva y recreativa activa del INDER Medellín. Proyecto del curso *Análisis de Datos Intermedio* (EstudIA).

- **Fuente:** [`kvs2-zsr7`](https://www.datos.gov.co/resource/kvs2-zsr7.json) · datos.gov.co (API Socrata)
- **Extracción usada:** 11 de diciembre de 2026
- **Una fila:** una oferta (un grupo o clase del INDER). No hay valor para sumar; se **cuentan ofertas**.

## 📑 Contenido

1. [Decisión que apoya](#-decisión-que-apoya)
2. [Resultados clave](#-resultados-clave)
3. [Flujo de datos](#-flujo-de-datos)
4. [Hallazgo principal: el control C2 falla](#-hallazgo-principal-el-control-c2-falla)
5. [Calidad de los datos](#-calidad-de-los-datos)
6. [Modelo de datos](#-modelo-de-datos)
7. [Cómo ejecutarlo](#-cómo-ejecutarlo)
8. [Estructura del repositorio](#-estructura-del-repositorio)
9. [Pendientes](#-pendientes)

## 🎯 Decisión que apoya

La coordinación de **Canas al Aire** (supuesto) revisa cada mes cuántos grupos activos hay por comuna, para decidir **dónde abrir grupos nuevos o reasignar formadores**.

**Fuera del recorte:** mapa de puntos (coordenadas dañadas), población DANE, asistencia, otras estrategias y nombres de formadores (datos personales).

## 📊 Resultados clave

| Indicador | Valor |
|---|---|
| Filas descargadas | 15.265 (100 % de la fuente) |
| Ofertas únicas (ids distintos) | 7.811 |
| Estrategias | 28 |
| Ofertas de Canas al Aire | 939 (1.877 filas con repetidos) |
| Comunas con más oferta (Canas al Aire) | Robledo 78 · Manrique 72 · Aranjuez 71 · Belén 70 |
| Comunas con menos oferta (Canas al Aire) | El Poblado 8 · Palmitas 7 |
| Ofertas vencidas pero «Activo» | 162 (0 en Canas al Aire) |

> ⚠️ Más oferta no significa más cobertura: falta dividir por la población de cada comuna.

## 🔄 Flujo de datos

```mermaid
flowchart LR
    A[API datos.gov.co<br/>kvs2-zsr7] --> B[raw<br/>JSON con procedencia]
    B --> C[staging<br/>stg_ofertas]
    C --> D[modelo<br/>fct_ofertas + dimensiones]
    D --> E{4 controles<br/>C1 a C4}
    E -- pasan --> F[publicado<br/>ofertas por comuna]
    E -- fallan --> G[DETENIDO<br/>no publica]
```

| Paso | Qué hace |
|---|---|
| Extraer | Páginas de 5.000 filas ordenadas por `:id`; compara contra `count(*)` |
| Limpiar | Texto a minúsculas, fechas a `date`, `distinct` quita filas idénticas |
| Modelar | Tablas `dim_disciplina`, `dim_comuna`, `dim_fecha` y `fct_ofertas` |
| Controlar | 4 consultas SQL que cuentan problemas |
| Publicar | Solo si los 4 controles dan 0; anota la corrida en la bitácora |

## 🚨 Hallazgo principal: el control C2 falla

| Control | Qué revisa | Problemas | Resultado |
|---|---|---|---|
| C1 · No vacío | `oferta_id`, `fecha`, `comuna` | 0 | ✅ |
| **C2 · Único** | Una oferta = una fila | **649** | ❌ |
| C3 · Valor permitido | `estado` ∈ {activo, inactivo} | 0 | ✅ |
| C4 · Relación | Disciplina existe en la dimensión | 0 | ✅ |

El flujo **se detiene y no publica**: es el comportamiento esperado.

**Por qué se repiten los 649 ids** (8.460 filas tras `distinct` − 7.811 ids):

| Qué cambia entre las dos copias | Ids |
|---|---|
| Solo `fecha_final` | 530 |
| Solo `nombre_escenario` (mismo grupo en dos sedes) | 87 |
| Otras combinaciones (comuna, disciplina, fecha inicial) | 32 |

**Regla propuesta:** una oferta = un id. Si hay dos versiones, se deja la de **fecha final más reciente**. Debe confirmarla el INDER.

## 🧹 Calidad de los datos

- **Repetidos:** 6.805 filas idénticas y 649 ids con dos versiones.
- **Comunas mal escritas:** 183 filas repiten la comuna («Laureles - Laureles») o traen dos distintas. Hay 132 filas en «Otros» (Bello, Barbosa…).
- **Vencidas pero activas:** 162 ofertas ya pasaron su fecha final (septiembre a noviembre) y siguen como `Activo`.
- **Sin horarios:** la extracción no incluye `lunes` a `domingo`.
- **Todo llega como texto:** el staging convierte tipos.
- **Sin coordenadas utilizables** y `nombre_proyecto` viene truncado en un caso.

## ⭐ Modelo de datos

```mermaid
erDiagram
    fct_ofertas }o--|| dim_comuna : comuna
    fct_ofertas }o--|| dim_disciplina : disciplina
    fct_ofertas }o--|| dim_fecha : fecha
    fct_ofertas {
        string oferta_id
        string disciplina
        string comuna
        date fecha
    }
    dim_comuna { string comuna }
    dim_disciplina { string disciplina }
    dim_fecha { date fecha
                int anio
                int mes }
```

## ▶️ Cómo ejecutarlo

Requisitos: Python 3.10+, `requests`, `duckdb`, `pandas`. Pensado para Google Colab.

```bash
pip install requests duckdb pandas
```

1. Abre `notebooks/Datos_deporte_y_recreacion.ipynb` en Colab.
2. Ejecuta la **celda 1** (conecta Drive) y la **celda 4** (extrae y guarda el JSON crudo).
3. Ejecuta staging, dimensiones y hecho (celdas 5 a 11).
4. Ejecuta el flujo completo:

```python
correr_flujo(ENTRADA)   # extrae, limpia, modela, controla y publica si todo pasa
```

Token opcional de datos.gov.co: guárdalo en los **Secretos de Colab** como `SOCRATA_TOKEN`. Nunca lo escribas en el código.

Consulta de comprobación de la paginación:

```
https://www.datos.gov.co/resource/kvs2-zsr7.json?$select=count(*)&$where=estado='Activo'
```

## 📁 Estructura del repositorio

```text
.
├── README.md
├── notebooks/
│   └── Datos_deporte_y_recreacion.ipynb
├── data/
│   └── raw/
│       └── banco06_kvs2-zsr7_20261211-173334.json   # crudo, sin modificar
├── dashboard/
│   └── dashboard_oferta_inder.html                  # tablero por estrategia
└── docs/
    ├── presentacion.pptx                            # 9 diapositivas
    └── dialogo_clase.md                             # guion para la clase
```

## 📝 Pendientes

- [ ] Agregar `lunes` a `domingo` al `select` y calcular los indicadores 2 y 3 (sesiones por semana).
- [ ] Confirmar con el INDER por qué un id aparece dos veces.
- [ ] Revisar los metadatos del portal: frecuencia de actualización.
- [ ] Cruzar con población del DANE: oferta por cada 1.000 habitantes.
- [ ] Pedir acceso a inscritos y asistencia.
- [ ] Separar las comunas «A - B» y mandarlas a revisión.
- [ ] Quitar del notebook los textos de otro conjunto (contratos, celdas 13, 15 y 16).

## 📄 Licencia y datos

Los datos son abiertos y pertenecen al INDER Medellín (datos.gov.co). Revisa su licencia antes de redistribuirlos. Este repositorio no incluye datos personales.
