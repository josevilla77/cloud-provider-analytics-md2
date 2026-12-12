# Datos, calidad y gobierno

**Responsable:** Jose Emiliano Villaverde. Fuente: dataset sintético del curso.
La solución cubre uso y costos, facturación, soporte y GenAI. Marketing y encuestas
no se incorporan al MVP porque no son necesarios para las cinco consultas obligatorias.

## Linaje y granos

| Fuente | Bronze | Silver | Gold |
|---|---|---|---|
| customers_orgs.csv | Clientes tipados, clave org_id | Nombre, región y plan normalizados | Enriquecimiento de eventos |
| users.csv | Usuarios tipados, clave user_id | No se promueve en este alcance | No interviene en los cinco marts |
| billing_monthly.csv | Facturas, clave invoice_id | Créditos y FX; componentes en USD | revenue_by_org_month: org_id, month |
| support_tickets.csv | Tickets, clave ticket_id | Severidad, fechas, CSAT y SLA | tickets_by_org_date: org_id, ticket_date, severity |
| usage_events_stream/*.jsonl | Streaming deduplicado por event_id | Calidad, join de clientes y variables | Costos diarios, ranking, anomalías y GenAI |

Landing conserva los originales. Bronze agrega ingest_ts y source_file; los CSV
también ingest_date. Las capas procesadas son Parquet. Eventos y marts diarios
particionan por fecha; facturas/revenue por mes; maestros por fecha de ingesta.
El ranking es pequeño y no necesita partición de directorio. Los checkpoints
pertenecen a su Bronze y se conservan juntos.

## Diccionario de campos principales

| Campo | Tipo | Significado |
|---|---|---|
| org_id | string / text | Organización; llave de enriquecimiento y consumo |
| event_id | string | Identificador natural del evento |
| event_ts / event_date | timestamp / date | Fecha UTC del evento y día de uso |
| service | string / text | Servicio normalizado a minúsculas |
| value / valor_numero | string / double | Medición original y conversión numérica |
| requests | double | value cuando metric=requests; cero para otras métricas |
| cpu_hours | double | value cuando metric=cpu_hours |
| storage_gb_hours | double | value cuando metric=storage_gb_hours |
| genai_tokens / tokens_totales | long / bigint | Tokens informados y suma por organización/día |
| carbon_kg | double | Carbono informado; desconocido permanece nulo |
| daily_cost_usd | double | Suma diaria de cost_usd_increment; se redondea a 6 decimales |
| event_count | long / bigint | Cantidad de eventos válidos que forman la fila Gold |
| fecha_corte / costo_14d | date / double | Fin de ventana y suma por organización/servicio en 14 días |
| flag_p99 / flag_iqr | boolean | daily_cost_usd supera el umbral del método |
| subtotal_usd | double | subtotal × exchange_rate_to_usd |
| credits_usd | double | créditos × FX; los créditos se restan |
| taxes_usd | double | impuestos × FX; los impuestos se suman |
| revenue_usd | double | (subtotal − créditos + impuestos) × FX |
| invoice_count | long / bigint | Facturas válidas de la organización/mes |
| ticket_date / severity | date / string | Día de creación y severidad normalizada |
| ticket_count / sla_breach_count | long / bigint | Tickets del grupo e incumplimientos del mismo grupo |
| sla_breach_rate | double | Incumplimientos / tickets; rango de 0 a 1 |
| csat_promedio / csat_respuestas | double / long | Media y cantidad de respuestas válidas, sin imputar vacíos |
| csat_fuera_rango | boolean | Respuesta fuera de la escala supuesta configurada |
| costo_estimado_usd | double | Suma de costos incrementales en eventos GenAI con tokens informados |
| eventos_con_tokens | long / bigint | Cobertura del cálculo GenAI; no incluye desconocidos |
| motivo / costo_invalido | string / boolean | Primera regla incumplida y bandera específica de costo |

La normalización de revenue aplica el FX suministrado, incluso si la moneda dice
USD y la tasa difiere de 1. Es una decisión del ejercicio sobre una fuente sintética;
no se corrige la tasa sin una fuente que permita verificarla. No se suman monedas
originales entre sí. Los dobles y el redondeo son suficientes para este MVP; un
sistema contable real debería definir precisiones decimales y reglas de redondeo.

## Calidad y conservación

- Eventos: clave y fecha válidas, costo no nulo/NaN y >= -0.01, unidad cuando hay
  value y conversión numérica. Los descartados conservan motivo y bandera de costo.
- El dataset original tiene IDs y timestamps utilizables. Un timestamp nulo puede
  ser descartado antes por el operador stateful; no se promete recuperarlo en
  Quarantine si se cambia la fuente. La validación previa de nuevas fuentes queda
  como limitación. Los balances automatizados detectan pérdidas con la fuente actual.
- Facturas: claves, mes, moneda y FX válidos; subtotal e impuestos no negativos.
  Créditos vacíos equivalen a cero. Los subtotales negativos se aíslan, pues no hay
  tipo de documento para distinguir una nota de crédito de un dato defectuoso.
- Tickets: claves, creación, severidad y SLA conocidos; resolución no anterior a
  creación. CSAT vacío no es cero; fuera de 1–5 se marca y se excluye sólo del promedio.
  La escala es un supuesto configurable que debe confirmarse con el dueño de la fuente.
- Quarantine tiene carpetas separadas para eventos, facturas y tickets. Las filas
  se conservan para revisión, sin corregir el original ni borrarlas silenciosamente.
- Los campos v2 (tokens/carbono) permanecen nulos en v1. No se infiere cobertura
  completa de GenAI a partir del total parcial de eventos con tokens informados.

## Modelo de serving

| Tabla | Clave de partición | Orden dentro de la partición | Consulta |
|---|---|---|---|
| org_daily_usage_by_service | org_id | event_date, service | Costos y requests entre fechas |
| top_services_14d | org_id, fecha_corte | costo_14d DESC, service | Top-5 materializado |
| tickets_by_org_date | org_id, severity | ticket_date | Críticos en los últimos 30 días del histórico |
| revenue_by_org_month | org_id | month | Revenue mensual con componentes USD |
| genai_tokens_by_org_date | org_id | event_date | Tokens y costo estimado entre fechas |

No hay joins ni ordenamientos globales en Cassandra. Las transformaciones se hacen
en Spark. Todas las consultas usan su partición y no necesitan ALLOW FILTERING.
Los conteos globales de prueba son aceptables sólo para este dataset pequeño.

## Gobierno, seguridad y operación

Jose ejecuta, conserva evidencia, revisa Quarantine y explica el resultado. Los
maestros son dimensiones académicas; no existe un equipo operativo ni un dueño
empresarial real en este ejercicio. Los supuestos quedan registrados para revisión.

Accesos a Astra privados y separados del repositorio. El token se solicita con
getpass y el bundle se sube temporalmente a Colab. Las salidas de descarga sólo
incluyen capas, checkpoints, evidencia y configuración sin secretos. Los datos
son sintéticos y de uso académico; revisar siempre las salidas antes de publicarlas.
No usar este procedimiento con datos personales reales sin controles adicionales.

Observabilidad: conteos por capa, motivos de descarte, cantidad de CSAT marcados,
comparación analítica, número/tamaño de Parquet, pruebas.txt y conteos Astra antes y
después. El notebook registra el paso que falla y detiene la ejecución. No hay
alertas, monitor ni servicio permanente de producción.

Retención: conservar Landing y evidencias hasta la evaluación; limpiar resultados
temporales después de guardar copia. No se eliminan automáticamente los checkpoints.
La carpeta E2 y su commit sirven para comparar la evolución del trabajo.
