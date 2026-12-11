Oferta institucional del INDER Medellín: de los datos a la decisión

Proyecto del curso Análisis de Datos Intermedio (EstudIA). Usa el conjunto abierto Oferta institucional activa del INDER Medellín (datos.gov.co, código kvs2-zsr7).

1. Qué decisión apoya

La coordinación de Canas al Aire (supuesto) mira cada mes cuántos grupos activos hay por comuna, para decidir dónde abrir grupos nuevos o reasignar formadores.

2. Qué es una fila

Una oferta: un grupo o clase del INDER, en un escenario, con fechas de inicio y fin. No hay valor para sumar: se cuentan ofertas.

3. Qué pasó con los datos (extracción del 11 dic 2026)
Paso	Filas
Descargadas de la API (4 páginas de 5.000, orden :id)	15.265
Después de quitar filas idénticas (distinct, staging)	8.460
Ofertas únicas (ids distintos)	7.811
Ids que siguen repetidos después del staging	649

La descarga cubre el 100 % de la fuente (15.265 de 15.265).

4. Hallazgo principal: el control C2 falla

El notebook tiene 4 controles. Tres pasan (no vacío, estado permitido, relación con disciplina). El C2 (único) encuentra 649 ids repetidos, por eso el flujo se detiene y no publica.

Por qué se repiten (en 649 ids con versiones distintas):

530 solo cambian la fecha_final.
100 cambian el escenario (el mismo grupo aparece en dos sedes).
El resto cambia comuna, disciplina o fecha inicial.

Regla propuesta: una oferta = un id. Si hay dos versiones, se deja la de fecha final más reciente. Esto debe confirmarlo la fuente (INDER).

5. Otros problemas encontrados
Comunas mal escritas: 183 filas traen la comuna repetida («Laureles - Laureles») o dos comunas distintas. Hay 132 filas «Otros» (Bello, Barbosa…).
Vencidas pero «Activo»: 162 ofertas únicas ya pasaron su fecha final (septiembre a noviembre) y siguen activas.
Sin horarios: esta extracción no trae lunes a domingo, así que no se pueden calcular los indicadores 2 y 3 del cuaderno.
Todo llega como texto: el staging lo convierte a fecha y minúsculas.
6. Resultados para Canas al Aire (ofertas únicas)
939 ofertas (1.877 filas antes de quitar repetidos).
Más oferta: Robledo 78, Manrique 72, Aranjuez 71, Belén 70.
Menos oferta: El Poblado 8, Palmitas 7.
0 ofertas vencidas.
7. Qué falta y cómo completarlo
Falta	Cómo se completa
Columnas lunes a domingo (horarios)	Agregarlas al select de la extracción (E5, celda 4). Con ellas salen los indicadores 2 y 3
Qué significa que una oferta esté repetida	Preguntar al INDER o revisar los metadatos del portal
Cada cuánto se actualiza la fuente	Metadatos de datos.gov.co
Población por comuna (DANE)	Cruzar con dim_comuna para medir oferta por cada 1.000 personas
Inscritos y asistencia	Pedir acceso; no es público
Normalizar dim_comuna	Separar «A - B» en filas de revisión; unir «Otros» aparte
Corregir el staging	Quitar vestigios de contratos (textos y nombres de otro conjunto)
8. Archivos
README.md: este documento.
Presentación (deck) de 9 diapositivas.
Tablero (HTML) con filtro por estrategia.
banco06_kvs2-zsr7_*.json: datos crudos con procedencia, sin modificar.
9. Cómo repetirlo
Abrir el notebook y ejecutar la celda 1 (Drive) y la celda 4 (extraer).
Ejecutar staging, dimensiones y hecho (celdas 5 a 11).
Ejecutar correr_flujo(ENTRADA). Si C2 falla, se detiene: es lo esperado hasta aplicar la regla de la sección 4.
