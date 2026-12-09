from src.config import get_client, model
from rich.console import Console
from rich.markdown import Markdown
from rich.prompt import Prompt
from src.security.content_safety import check_safety
from src.style.gradient import greeting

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
    greeting()

    user_input = Message(Prompt.ask("[bold cyan]Você[/bold cyan]"))
    
    #Checking safety
    check = check_safety(user_input.message)
    while not check[0]:
        console.print(f"[bold red]{check[1]}[/bold red]")
        user_input = Message(Prompt.ask("[bold cyan]Você[/bold cyan]"))
        check = check_safety(user_input.message)

    history = []
    history.append(user_input.format())
    while user_input.message != "q":
        response = llm_call(history)
        console.print(Markdown(response))
        history.append(Message(response, "assistant").format())
        user_input = Message(Prompt.ask("[bold cyan]Você[/bold cyan]"))

        #Checking safety
        check = check_safety(user_input.message)
        while not check[0]:
            console.print(f"[bold red]{check[1]}[/bold red]")
            user_input = Message(Prompt.ask("[bold cyan]Você[/bold cyan]"))
            check = check_safety(user_input.message)
        history.append(user_input.format())

chat_bot()

if __name__ == "__main__":
    pass
