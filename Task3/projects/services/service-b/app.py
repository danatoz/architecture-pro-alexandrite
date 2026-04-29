import os
from fastapi import FastAPI
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource, SERVICE_NAME
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

OTLP_ENDPOINT = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://simplest-collector:4318")
SERVICE = os.getenv("OTEL_SERVICE_NAME", "compute-service")

resource = Resource.create({SERVICE_NAME: SERVICE})
exporter = OTLPSpanExporter(endpoint=f"{OTLP_ENDPOINT}/v1/traces")
provider = TracerProvider(resource=resource)
provider.add_span_processor(BatchSpanProcessor(exporter))
trace.set_tracer_provider(provider)

app = FastAPI(title="Compute Service")
FastAPIInstrumentor.instrument_app(app)

tracer = trace.get_tracer(__name__)

@app.get("/")
def compute_price():
    with tracer.start_as_current_span("compute-price") as span:
        price = 100_500.00

        span.set_attribute("compute-price", price)

        return {
            "service": SERVICE,
            "price": price,
            "currency": "RUB",
            "compute_time_sec": 2.5,
        }
