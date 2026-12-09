from azure.ai.contentsafety.models import AnalyzeTextOptions
from src.config import client_safety

def check_safety(text: str, threshold: int = 4) -> tuple[bool, str]:
    response = client_safety.analyze_text(AnalyzeTextOptions(text=text))
    for c in response.categories_analysis:
        if c["severity"] >= threshold:
            return [False, f"Invalid Message, we detected signs of {c["category"].lower()}"]
    return [True, "Valid Message"]
    

if __name__ == "__main__":
    pass