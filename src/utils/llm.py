from src.config import get_client, model
from rich.console import Console
from src.security.content_safety import check_safety
from rich.prompt import Prompt
from opentelemetry import trace
from src.extractors.language import analyze_language

tracer = trace.get_tracer("usages_tracing")

class Message:
    def __init__(self, message: str, role: str = "user"):
        self.role = role
        self.message = message

    def format(self):
        return {"role": self.role, "content": self.message}

@tracer.start_as_current_span("llm_call")
def llm_call(history: list[dict]):
    llm_span = trace.get_current_span()

    client = get_client().get_openai_client()
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": "Voce é um cara engraçado"}, *history],
    )

    llm_span.set_attribute("gen_ai.operation.name", "chat")
    llm_span.set_attribute("gen_ai.request.model", model)
    llm_span.set_attribute("gen_ai.usage.input_tokens", response.usage.prompt_tokens)
    llm_span.set_attribute("gen_ai.usage.output_tokens", response.usage.completion_tokens)

    return response.choices[0].message.content

@tracer.start_as_current_span("chat_turn")
def run_turn(history, input: Message, id: str) -> Message:
    span = trace.get_current_span()
    span.set_attribute("conversation.id", id)
    console = Console()

    #Checking safety
    check = check_safety(input.message)
    while not check[0]:
        console.print(f"[bold red]{check[1]}[/bold red]")
        input = Message(Prompt.ask("[bold cyan]Você[/bold cyan]"))
        check = check_safety(input.message)

    #Language Analyses
    language = analyze_language(input.message)
    redacted = language["redacted_text"]
    
    history.append(Message(redacted).format())

    #llm_call
    response = Message(llm_call(history), "assistant")

    #llm child span
    history.append(response.format())

    span.set_attribute("chat.history_length", len(history))
    span.set_attribute("llm_call", len(history))

    return Message(response.message)
    

if __name__ == "__main__":
    pass
