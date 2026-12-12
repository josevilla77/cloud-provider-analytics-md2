# Guion para la defensa por llamada

**Jose Emiliano Villaverde** · Minería de Datos II - ISTEA

Recorrido orientativo de 8–10 minutos. Usar las diapositivas como apoyo y abrir
el notebook cuando el profesor pida evidencia. El guion ayuda a explicar, no a
memorizar. Toda cifra corresponde a la ejecución del 12/12/2026.

## 1. Presentación del trabajo — 20 segundos

«El proyecto representa a un proveedor de servicios cloud. Construí un pipeline
con PySpark para transformar archivos de clientes, facturas, tickets y eventos
de uso en tablas que se puedan consultar en Cassandra/AstraDB.»

Trabajo individual. La segunda entrega ya tenía costos y ranking. En el final
completé revenue, soporte y GenAI, comparé dos métodos de anomalías y agregué tests.

## 2. Problema y datos — 40 segundos

Las fuentes combinan CSV de maestros y facturación con JSONL que simulan eventos
continuos. Son datos sintéticos del curso. Procesé 80 clientes, 800 usuarios,
240 facturas, 1.000 tickets y 43.200 eventos. Las preguntas de consumo son costos
por fechas, servicios más caros, tickets críticos y SLA, revenue mensual y tokens.
Los datos tienen inconsistencias y dos versiones del esquema de eventos.

## 3. Arquitectura — 55 segundos

Explicar el diagrama desde Landing hasta Astra. Landing conserva los originales.
Bronze define tipos y agrega metadatos. Silver limpia, enriquece eventos con
clientes y calcula variables. Gold agrupa por los granos que necesita cada consulta.
Astra guarda tablas ya preparadas para su lectura.

«Elegí un patrón híbrido: los CSV llegan por batch y los eventos usan Structured
Streaming. availableNow procesa los archivos pendientes y termina. Las capas
posteriores se reconstruyen por lotes, así que no afirmo tener un servicio continuo.»

## 4. Calidad y balance — 50 segundos

Mostrar 43.200 = 40.956 válidos + 2.244 en Quarantine. Hay 211 eventos con costo
inválido dentro de los 2.244, no se suman como otro descarte aparte. Las reglas
revisan ID, fecha, costo, unidad cuando hay value y conversión numérica.

Las 13 facturas con subtotal negativo se aíslan porque la fuente no indica si
son notas de crédito. Los 40 CSAT fuera de la escala supuesta se marcan y quedan
fuera del promedio, pero sus tickets siguen contando para volumen y SLA.

## 5. Reglas de negocio — 50 segundos

Revenue usa (subtotal − créditos + impuestos) × FX. Crédito vacío equivale a cero.
Aplico el FX que trae el dataset, incluso para USD, y explicito esa decisión.

SLA breach rate es incumplimientos / tickets del mismo grupo. En la consulta de
críticos ambos conteos corresponden a críticos. Un CSAT faltante no es cero.

GenAI suma tokens informados y costos incrementales de esos eventos. No supongo
una tarifa comercial ni completo los tokens desconocidos de v1 como cero.

## 6. Modelo de Cassandra — 60 segundos

«Diseñé las tablas a partir de sus consultas. La tabla diaria particiona por
organización y ordena por fecha/servicio. El ranking tiene su propia tabla con
costo descendente. No leo toda la tabla diaria para calcular Top-N en Cassandra.»

Soporte particiona por organización y severidad para filtrar críticos entre fechas.
Revenue usa organización/mes. GenAI usa organización/día. Las consultas no necesitan
ALLOW FILTERING. En la defensa se puede abrir consultas.cql y señalar estas claves.

## 7. Resultados de serving — 45 segundos

Las cinco tablas tienen 11.050, 262, 227, 984 y 848 filas. Las consultas de ejemplo
responden con 33, 3, 2, 3 y 28 filas respectivamente. Las fechas pertenecen al
histórico del dataset, no al día actual. Elijo organizaciones con datos para cada
dominio. Que el Top-5 devuelva tres servicios es correcto: cinco es el máximo.

Mostrar la sección 34 del notebook o evidencia/cinco_consultas.json. Los dos días
críticos del ejemplo tienen tasa cero, sin extrapolar eso a todos los tickets.

## 8. Comparación de anomalías — 60 segundos

P99 usa el percentil 99 como umbral. IQR es Q3 − Q1 y el límite superior es
Q3 + 1.5 × IQR. Sobre 11.050 filas diarias obtuve:

| Método | Umbral USD | Filas marcadas |
|---|---:|---:|
| P99 | 61.2773 | 111 |
| IQR | 40.53965 | 466 |

Todas las de P99 también aparecen en IQR. IQR propone más candidatos para revisar.
No puedo afirmar que sean errores ni comparar precisión porque no hay etiquetas.
Uso umbrales globales y el histórico completo: es análisis retrospectivo. Un
siguiente paso sería calibrar por servicio y evaluar usando sólo historia anterior.

## 9. Tests e idempotencia — 60 segundos

«Tras la devolución del profesor trasladé varias verificaciones a seis tests
unittest. Revisan balances, calidad y variables, claves y sumas, revenue contra
el CSV original, tickets/SLA, y GenAI/anomalías.»

Mostrar el log: seis tests, cero fallos y cero errores. Después distinguir:

- Checkpoint: recuerda el avance de la consulta de streaming.
- Watermark: limita el estado y determina qué eventos son demasiado tardíos.
- overwrite: reconstruye Gold en vez de agregar otra copia.
- Upsert: la misma clave actualiza la fila en Astra.

El ranking requiere borrar y reconstruir su partición porque el costo es parte de
la clave. Si cambia, un INSERT solo podría dejar la fila anterior. Esa reconstrucción
no es atómica: si se interrumpe se repite antes de consultar.

La prueba de tardíos queda separada del dataset: entran A, duplicado de A, B y un
evento demasiado tardío. El resultado es A y B. La recarga de Astra mantiene
idénticos los conteos de las cinco tablas.

## 10. Gobierno y reproducción — 45 segundos

Yo soy responsable de ejecutar y revisar Quarantine. source_file e ingest_ts
identifican origen e ingestión. El diccionario y el diagrama describen el linaje.
config.json externaliza rutas, keyspace y umbrales sin guardar secretos.

Para reproducir: Colab con Python 3.12 y Spark 3.5.3, configuración y ZIP original.
Astra requiere base y accesos propios. El token se pide con getpass. Los ZIP de
resultados excluyen bundle y token. Para empezar limpio se cambia BASE y keyspace;
para reanudar se mantienen Bronze y su checkpoint juntos.

## 11. Limitaciones y cierre — 45 segundos

La escala CSAT y el tratamiento de facturas son supuestos documentados. Los nulos
v1 limitan el histórico conocido de GenAI. La carga usa collect porque el dataset
es pequeño y los count(*) globales se usan sólo para comprobar la entrega.

Ante una fuente nueva hay que revisar timestamps antes del operador stateful y
los contratos de calidad. Los upserts no eliminan claves que desaparecieron de
la fuente: un nuevo snapshot con bajas requiere una reconstrucción controlada.

«El MVP ejecuta el flujo completo y responde las cinco preguntas desde Astra.
Puedo mostrar los resultados, las pruebas y las decisiones que lo sostienen.»

## Recorrido de demostración

Tener abiertas tres pestañas: repositorio, notebook ejecutado y Astra. No mostrar
el token ni el contenido del bundle al compartir pantalla.

1. README: señalar las instrucciones, versiones y archivos de evidencia.
2. Notebook, pasos 13–15: reglas de eventos, Quarantine y variables Silver.
3. Pasos 18–23: marts Gold y comparación P99/IQR.
4. Pasos 25–28: repetición, tardíos y seis tests automáticos.
5. Pasos 31–34: claves Cassandra, carga, recarga y cinco consultas.
6. Si el profesor lo solicita, repetir una consulta desde CQL console usando
   evidencia/consultas_ejecutadas.cql. El notebook cierra su conexión al terminar;
   para consultar de nuevo desde Python hay que reconectar primero.

El notebook ya incluye sus resultados. Una ejecución desde cero necesita instalación,
subir archivos y accesos privados. Si solicitan reproducirlo, seguir el Quickstart.
Si falla la conexión durante la llamada, mostrar las salidas guardadas y explicar
qué paso depende de conectividad. No presentar evidencia local como consulta real.

## Preguntas de repaso

**¿Por qué Parquet?** Conserva tipos, permite leer columnas y admite particionar.
Es el formato intermedio que pide la consigna y lo gestiona Spark.

**¿Qué significa el grano?** Qué representa una fila. En costos es una organización,
un día y un servicio. Las agregaciones y las claves deben respetar esa combinación.

**¿Por qué watermark de 90 días?** El lote histórico abarca unos 60 días. El horizonte
permite cargarlo sin descartar fechas de ese histórico. La prueba aparte de diez
minutos demuestra el mecanismo de tardíos. No es una política universal de producción.

**¿Por qué tres servicios en Top-5?** Esa organización tiene tres en la ventana.
LIMIT 5 fija un máximo y el orden ya está definido en la tabla.

**¿Quarantine y anomalías son lo mismo?** Quarantine conserva filas que incumplen
las reglas de ingreso. Los flags P99/IQR marcan costos válidos pero inusuales para
revisión. Las 111 filas P99 no son los 211 costos inválidos de los eventos.

**¿IQR es mejor que P99?** Con esta evidencia sólo puedo decir que marca más filas.
Para medir precisión necesitaría etiquetas o revisión de negocio.

**¿Qué significa que SLA sea cero en la consulta?** En esos grupos no hay
incumplimientos registrados. No demuestra ausencia de incumplimientos en todo el dataset.

**¿Por qué no usar la fecha actual para 14/30 días?** El dataset es histórico de
2025. Una ventana desde hoy podría devolver vacío sin evaluar el procesamiento.

**¿Qué pasa si cambia el costo del ranking?** Forma parte de la clave de orden, por
eso reconstruyo la partición antes de insertar. Conservarla dejaría filas viejas.

**¿Qué escalarías?** Evitaría collect y conteos globales, definiría particiones y
cargas distribuidas, y mejoraría monitoreo y reconstrucción de snapshots.

**¿Cómo usaste IA?** Como apoyo para consultas técnicas y revisión. Debo distinguir
lo que comprendí y probé, explicar el código y reconocer las limitaciones que todavía
existen. No atribuirme verificaciones o resultados que no realicé.
