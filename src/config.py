from dotenv import load_dotenv
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.contentsafety import ContentSafetyClient
from azure.monitor.opentelemetry import configure_azure_monitor

load_dotenv()

model = os.getenv("MODEL_DEPLOYMENT_NAME")
endpoint = os.getenv("PROJECT_ENDPOINT")
safety_endpoint = os.getenv("CONTENT_SAFETY_ENDPOINT")

if not model or not endpoint or not safety_endpoint:
    raise ValueError("A variável de não foi encontrada no arquivo .env")

credencial = DefaultAzureCredential()
client_safety = ContentSafetyClient(endpoint=safety_endpoint, credential=credencial)

def get_client():
    return AIProjectClient(endpoint=endpoint, credential=credencial)

def setup_telemetry():
    configure_azure_monitor(credential=credencial)
