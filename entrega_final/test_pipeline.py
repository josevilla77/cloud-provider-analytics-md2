"""Pruebas sobre los Parquet reales. No necesita acceso a Astra."""
import io
import unittest
from pathlib import Path
from decimal import Decimal
import csv
from pyspark.sql import functions as F


def ejecutar_pruebas(spark, base):
    bronze = spark.read.parquet(base + "/datalake/bronze/usage_events")
    silver = spark.read.parquet(base + "/datalake/silver/usage_events")
    quarantine = spark.read.parquet(base + "/datalake/quarantine/eventos")
    gold = spark.read.parquet(base + "/datalake/gold/org_daily_usage_by_service")

    class PruebasPipeline(unittest.TestCase):
        def test_balance_e_identificadores(self):
            self.assertEqual(bronze.count(), silver.count() + quarantine.count())
            self.assertEqual(bronze.count(), bronze.select("event_id").distinct().count())
            self.assertEqual(silver.join(quarantine.select("event_id"), "event_id").count(), 0)
            self.assertEqual(gold.agg(F.sum("event_count")).first()[0], silver.count())

        def test_calidad_y_variables(self):
            invalidos = silver.filter("event_id is null OR event_ts is null OR costo_invalido OR (value is not null AND unit is null)")
            self.assertEqual(invalidos.count(), 0)
            for nombre in ["requests", "cpu_hours", "storage_gb_hours"]:
                esperado = F.when(F.col("metric") == nombre, F.col("valor_numero")).otherwise(0)
                self.assertEqual(silver.filter(~F.col(nombre).eqNullSafe(esperado)).count(), 0)
            self.assertEqual(quarantine.filter("motivo is null").count(), 0)

        def test_claves_gold_y_costos(self):
            claves = {
                "org_daily_usage_by_service": ["org_id", "event_date", "service"],
                "cost_anomaly_mart": ["org_id", "event_date", "service"],
                "revenue_by_org_month": ["org_id", "month"],
                "tickets_by_org_date": ["org_id", "ticket_date", "severity"],
                "genai_tokens_by_org_date": ["org_id", "event_date"],
                "top_services_14d": ["org_id", "fecha_corte", "service"]}
            for nombre, clave in claves.items():
                df = spark.read.parquet(base + "/datalake/gold/" + nombre)
                self.assertEqual(df.count(), df.select(*clave).distinct().count(), nombre)
            self.assertAlmostEqual(silver.agg(F.sum("cost_usd_increment")).first()[0],
                                   gold.agg(F.sum("daily_cost_usd")).first()[0], places=5)

        def test_revenue_contra_csv_original(self):
            ruta = Path(base) / "datalake/landing/billing_monthly.csv"
            with ruta.open() as archivo:
                filas = list(csv.DictReader(archivo))
            # Referencia independiente con Decimal sobre el CSV del curso.
            total = sum((Decimal(f["subtotal"]) - Decimal(f["credits"] or "0") + Decimal(f["taxes"]))
                        * Decimal(f["exchange_rate_to_usd"]) for f in filas if Decimal(f["subtotal"]) >= 0)
            revenue = spark.read.parquet(base + "/datalake/gold/revenue_by_org_month")
            self.assertAlmostEqual(float(total), revenue.agg(F.sum("revenue_usd")).first()[0], places=4)
            facturas = spark.read.parquet(base + "/datalake/silver/billing_monthly")
            descartadas = spark.read.parquet(base + "/datalake/quarantine/facturas")
            self.assertEqual(len(filas), facturas.count() + descartadas.count())

        def test_tickets_y_sla(self):
            tickets = spark.read.parquet(base + "/datalake/silver/support_tickets")
            descartados = spark.read.parquet(base + "/datalake/quarantine/tickets")
            originales = spark.read.parquet(base + "/datalake/bronze/support_tickets")
            resumen = spark.read.parquet(base + "/datalake/gold/tickets_by_org_date")
            self.assertEqual(originales.count(), tickets.count() + descartados.count())
            self.assertEqual(tickets.count(), resumen.agg(F.sum("ticket_count")).first()[0])
            self.assertEqual(tickets.filter("sla_breached").count(), resumen.agg(F.sum("sla_breach_count")).first()[0])
            self.assertEqual(resumen.filter("sla_breach_rate < 0 OR sla_breach_rate > 1").count(), 0)

        def test_genai_y_comparacion(self):
            genai = spark.read.parquet(base + "/datalake/gold/genai_tokens_by_org_date")
            origen = silver.filter("service = 'genai' AND genai_tokens is not null AND genai_tokens >= 0")
            self.assertEqual(origen.agg(F.sum("genai_tokens")).first()[0], genai.agg(F.sum("tokens_totales")).first()[0])
            self.assertEqual(origen.count(), genai.agg(F.sum("eventos_con_tokens")).first()[0])
            anomalias = spark.read.parquet(base + "/datalake/gold/cost_anomaly_mart")
            self.assertEqual(gold.count(), anomalias.count())
            self.assertEqual(anomalias.filter("flag_p99 is null OR flag_iqr is null").count(), 0)

    salida = io.StringIO()
    resultado = unittest.TextTestRunner(stream=salida, verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(PruebasPipeline))
    print(salida.getvalue())
    Path(base + "/evidencia/pruebas.txt").write_text(salida.getvalue())
    resumen = {"ejecutadas": resultado.testsRun, "fallos": len(resultado.failures), "errores": len(resultado.errors)}
    assert resultado.wasSuccessful(), "Revisar evidencia/pruebas.txt"
    return resumen


if __name__ == "__main__":
    import os
    from pyspark.sql import SparkSession
    spark = SparkSession.builder.master("local[2]").getOrCreate()
    try:
        ejecutar_pruebas(spark, os.environ.get("MD2_BASE", "/content/md2_final_jose"))
    finally:
        spark.stop()
