from azure.ai.contentsafety.models import AnalyzeTextOptions
from src.config import client_safety
from opentelemetry import trace

tracer = trace.get_tracer("usages_tracing")

@tracer.start_as_current_span("check_safety")
def check_safety(text: str, threshold: int = 4) -> tuple[bool, str]:
    span = trace.get_current_span()
    response = client_safety.analyze_text(AnalyzeTextOptions(text=text))
    for c in response.categories_analysis:
        if c["severity"] >= threshold:
            span.set_attribute("safety.passed", False)
            span.set_attribute("safety.blocked_reason", c["category"].lower())
            return [False, f"Invalid Message, we detected signs of {c["category"].lower()}"]
    span.set_attribute("safety.passed", True)
    return [True, "Valid Message"]
    

if __name__ == "__main__":
    pass