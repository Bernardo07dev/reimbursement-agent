from src.agent.tools import tool
import json
from src.config import client_document
from azure.ai.documentintelligence.models import AnalyzeDocumentRequest
from src.security.shieldPrompt import shield_prompt
from opentelemetry import trace

tracer = trace.get_tracer(__name__)

class Receipt:
    def __init__(self, receipt: dict):
        total = receipt.get("Total", {})
        cur = total.get("valueCurrency", {})

        self.merchant_name = receipt.get("MerchantName", {}).get("valueString")
        self.date = receipt.get("TransactionDate", {}).get("valueDate")
        self.time = receipt.get("TransactionTime", {}).get("valueTime")
        self.receipt_type = receipt.get("ReceiptType", {}).get("valueString")
        self.currency = cur.get("currencyCode")
        self.subtotal = receipt.get("Subtotal", {}).get("valueCurrency", {}).get("amount")
        self.tax = receipt.get("TotalTax", {}).get("valueCurrency", {}).get("amount")
        self.total = cur.get("amount")
        self.confidence = total.get("confidence")
        self.items = [
            {
                "description": i["valueObject"].get("Description", {}).get("valueString"),
                "quantity": i["valueObject"].get("Quantity", {}).get("valueNumber"),
                "total_price": i["valueObject"].get("TotalPrice", {}).get("valueCurrency", {}).get("amount"),
            }
            for i in receipt.get("Items", {}).get("valueArray", [])
        ]
    
    def output(self):
        return vars(self)

class Document:
    def __init__(self, receipt: Receipt, attack_detected: bool):
        self.receipt = receipt
        self.attack_detected = attack_detected

    def output(self) -> str:
        payload = (
            {"attack_detected": True, "data": None}
            if self.attack_detected
            else {"attack_detected": False, "data": self.receipt.output()}
        )
        return json.dumps(payload, ensure_ascii=False)


path = "./sample-receipt.png"

@tracer.start_as_current_span("extract_document")
@tool
def extract_doc(path: str):
    """Extrai campos estruturados (estabelecimento, data, itens, total e confiança) de um recibo ou nota fiscal
     em PDF ou imagem local, validando contra prompt injection. Use quando o usuário informar o caminho de um comprovante de reembolso.

    Args:
        path: Caminho local do arquivo (PDF ou imagem).

    Returns:
        JSON com `attack_detected` e `data` (null se houver ataque), ou None se nenhum documento for encontrado.
    """

    span = trace.get_current_span()
    with open(path, "rb") as file:
        body = AnalyzeDocumentRequest(bytes_source=file.read())
        poller = client_document.begin_analyze_document("prebuilt-receipt", body)
        result = poller.result()

        # 2. Metadados do trace (sem conteúdo sensível)
        span.set_attribute("document.model_id", "prebuilt-receipt")
        span.set_attribute("document.page_count", len(result.pages))
        span.set_attribute("document.found", bool(result.documents))

        if not result.documents:
            return None

        fields = result.documents[0].fields
        span.set_attribute("document.field_count", len(fields))
        receipt = Receipt(fields)
        if receipt.confidence is not None:
            span.set_attribute("document.total_confidence", receipt.confidence)

    shield = shield_prompt(receipt.output())
    span.set_attribute("document.attack_detected", shield["attack_detected"])
    return Document(receipt, shield["attack_detected"]).output()