from src.config import setup_telemetry
from rich.markdown import Markdown
from rich.console import Console
from rich.prompt import Prompt
from src.security.content_safety import check_safety
from src.style.gradient import greeting
from src.utils.llm import Message, run_turn
import uuid

setup_telemetry()

def chat_bot():
    session_id = str(uuid.uuid4())
    console = Console()
    greeting()

    user_input = Message(Prompt.ask("[bold cyan]Você[/bold cyan]"))
    history = []

    while user_input.message != "q":
        run = run_turn(history, user_input, session_id)
        console.print(Markdown(run.message))
        user_input = Message(Prompt.ask("[bold cyan]Você[/bold cyan]"))


chat_bot()

if __name__ == "__main__":
    pass
