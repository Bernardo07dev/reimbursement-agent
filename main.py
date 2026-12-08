from src.config import get_client, model
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text

class Message():
    def __init__(self, message: str, role: str = "user"):
        self.role = role
        self.message = message
    
    def format(self):
        return {"role": self.role, "content": self.message}

def llm_call(history: list[Message]):
    client = get_client().get_openai_client()
    response = client.chat.completions.create(
        model=model, 
        messages=[{"role": "system", "content": "Voce é um cara engraçado"}, *history]
    )

    return response.choices[0].message.content

def chat_bot():
    console = Console()
    print(Panel("BEM VINDO AO REIMBURSMENT AGENT", title="REIMBURSMENT AGENT", border_style="blue"))
    user_input = Message(Prompt.ask("[bold cyan]Você[/bold cyan]"))
    history = []
    history.append(user_input.format())
    while user_input.message != "q":
        response = llm_call(history)
        console.print(Markdown(response))
        history.append(Message(response, "assistant").format())
        user_input = Message(Prompt.ask("[bold cyan]Você[/bold cyan]"))
        history.append(user_input.format())

chat_bot()

if __name__ == "__main__":
    pass
