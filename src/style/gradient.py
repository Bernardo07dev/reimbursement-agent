from rich.console import Console
from rich.text import Text
import pyfiglet

DEFAULT_COLORS = ["#00f5d4", "#00bbf9", "#4ea8de", "#72efdd", "#9b5de5", "#f15bb5"]
_console = Console(color_system="truecolor")


def gradient_text(text: str, colors: list[str] | None = None) -> None:
    """Print text with a horizontal TrueColor gradient."""
    palette = colors or DEFAULT_COLORS
    styled = Text()
    max_idx = max(len(text) - 1, 1)
    for i, ch in enumerate(text):
        color = palette[int(i / max_idx * (len(palette) - 1))]
        styled.append(ch, style=f"bold {color}")
    _console.print(styled)

def greeting():
    console = Console()
    gradient_text(pyfiglet.figlet_format("REIMBURSEMENT", font="big", width=100).rstrip())
    print(pyfiglet.figlet_format("AGENT", font="big", width=60).rstrip())
    print()
    console.print("[dim]Triagem inteligente de reembolsos e sinistros • Microsoft Foundry • Digite [bold yellow]q[/bold yellow] para sair[/dim]\n")