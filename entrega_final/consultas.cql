-- Crear el keyspace cloud_analytics_final desde la interfaz de Astra.
CREATE TABLE IF NOT EXISTS cloud_analytics_final.org_daily_usage_by_service (
org_id text, event_date date, service text, daily_cost_usd double, requests double,
genai_tokens bigint, carbon_kg double, event_count bigint,
PRIMARY KEY ((org_id), event_date, service));

CREATE TABLE IF NOT EXISTS cloud_analytics_final.top_services_14d (
org_id text, fecha_corte date, costo_14d double, service text,
PRIMARY KEY ((org_id, fecha_corte), costo_14d, service))
WITH CLUSTERING ORDER BY (costo_14d DESC, service ASC);

CREATE TABLE IF NOT EXISTS cloud_analytics_final.revenue_by_org_month (
org_id text, month date, subtotal_usd double, credits_usd double, taxes_usd double,
revenue_usd double, invoice_count bigint, PRIMARY KEY ((org_id), month));

CREATE TABLE IF NOT EXISTS cloud_analytics_final.tickets_by_org_date (
org_id text, severity text, ticket_date date, ticket_count bigint, sla_breach_count bigint,
sla_breach_rate double, csat_promedio double, csat_respuestas bigint,
PRIMARY KEY ((org_id, severity), ticket_date));

CREATE TABLE IF NOT EXISTS cloud_analytics_final.genai_tokens_by_org_date (
org_id text, event_date date, tokens_totales bigint, costo_estimado_usd double,
eventos_con_tokens bigint, PRIMARY KEY ((org_id), event_date));

-- costos: ejemplo calculado con el dataset original.
SELECT event_date,service,daily_cost_usd,requests FROM cloud_analytics_final.org_daily_usage_by_service WHERE org_id='org_0lvsnujz' AND event_date >= '2025-08-18' AND event_date <= '2025-08-31';

-- ranking: ejemplo calculado con el dataset original.
SELECT service,costo_14d FROM cloud_analytics_final.top_services_14d WHERE org_id='org_0lvsnujz' AND fecha_corte='2025-08-31' LIMIT 5;

-- soporte: ejemplo calculado con el dataset original.
SELECT ticket_date,ticket_count,sla_breach_count,sla_breach_rate FROM cloud_analytics_final.tickets_by_org_date WHERE org_id='org_w3zp08j3' AND severity='critical' AND ticket_date >= '2025-08-02' AND ticket_date <= '2025-08-31';

-- revenue: ejemplo calculado con el dataset original.
SELECT month,subtotal_usd,credits_usd,taxes_usd,revenue_usd FROM cloud_analytics_final.revenue_by_org_month WHERE org_id='org_0lvsnujz';

-- genai: ejemplo calculado con el dataset original.
SELECT event_date,tokens_totales,costo_estimado_usd FROM cloud_analytics_final.genai_tokens_by_org_date WHERE org_id='org_253j2d54' AND event_date >= '2025-07-18' AND event_date <= '2025-08-31';
