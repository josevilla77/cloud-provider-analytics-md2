-- Consultas ejecutadas realmente en esta corrida

-- costos
SELECT event_date,service,daily_cost_usd,requests FROM cloud_analytics_final.org_daily_usage_by_service WHERE org_id='org_0lvsnujz' AND event_date >= '2025-08-18' AND event_date <= '2025-08-31';

-- ranking
SELECT service,costo_14d FROM cloud_analytics_final.top_services_14d WHERE org_id='org_0lvsnujz' AND fecha_corte='2025-08-31' LIMIT 5;

-- soporte
SELECT ticket_date,ticket_count,sla_breach_count,sla_breach_rate FROM cloud_analytics_final.tickets_by_org_date WHERE org_id='org_w3zp08j3' AND severity='critical' AND ticket_date >= '2025-08-02' AND ticket_date <= '2025-08-31';

-- revenue
SELECT month,subtotal_usd,credits_usd,taxes_usd,revenue_usd FROM cloud_analytics_final.revenue_by_org_month WHERE org_id='org_0lvsnujz';

-- genai
SELECT event_date,tokens_totales,costo_estimado_usd FROM cloud_analytics_final.genai_tokens_by_org_date WHERE org_id='org_253j2d54' AND event_date >= '2025-07-18' AND event_date <= '2025-08-31';
