from src.config import setup_telemetry
from opentelemetry import trace

setup_telemetry()
tracer = trace.get_tracer(__name__)

with tracer.start_as_current_span("llm_call") as span:
    span.set_attribute("gen_ai.system", "openai")
    span.set_attribute("gen_ai.provider.name", "openai")
    span.set_attribute("gen_ai.operation.name", "chat")
    span.set_attribute("começo", 123)
    lista = [i for i in range(1000000)]
    print(lista)
    span.set_attribute("final", 123)


