from src.config import client_language
from opentelemetry import trace

client = client_language
tracer = trace.get_tracer(__name__)

@tracer.start_as_current_span("language")
def analyze_language(texto: str):
    span = trace.get_current_span()
    clean = client.recognize_pii_entities(documents=[texto], language="pt")[0]
    sentiment = client.analyze_sentiment(documents=[texto], language="pt")[0]

    if clean.is_error:
        raise ValueError("Erro de Document")

    if sentiment.is_error:
        raise ValueError("Erro de sentimento")

    span.set_attribute("has_pii", bool(clean.entities))
    span.set_attribute("pii_types", [e.category for e in clean.entities])
    span.set_attribute("sentiment", sentiment.sentiment)

    return {"redacted_text": clean.redacted_text, "sentiment_scores": sentiment.confidence_scores}


# -- Objeto Retornado --
# DataResultOrganizationUsageAudioSpeechesResult{
#     'redacted_text': 'Meu CPF ***********  e eu odeio minha vida',
#     'sentiment_scores': SentimentConfidenceScores(positive=0.0, neutral=0.0, negative=1.0)
# }