from dotenv import load_dotenv
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

load_dotenv()

model = os.getenv("MODEL_DEPLOYMENT_NAME")
endpoint = os.getenv("PROJECT_ENDPOINT")

if not model or not endpoint:
    raise ValueError("A variável não foi encontrada no arquivo .env")

credencial = DefaultAzureCredential()

def get_client():
    return AIProjectClient(endpoint=endpoint, credential=credencial)
