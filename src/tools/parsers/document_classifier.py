from src.tools.base import Tool, ToolResult
import os

class DocumentClassifier(Tool):
    def __init__(self):
        super().__init__(
            name="document_classifier",
            description="Classifies a financial document into types (income_statement, bank_statement, etc.).",
            parameters=[
                {"name": "file_path", "type": "str", "description": "Path to the document to classify."}
            ]
        )

    async def api_function(self, **kwargs):
        file_path = kwargs.get('file_path', "")
        filename = os.path.basename(file_path).lower()
        
        # Simple heuristic classification
        doc_type = "unknown"
        if "income" in filename or "pnl" in filename or "profit" in filename:
            doc_type = "income_statement"
        elif "bank" in filename or "statement" in filename:
            doc_type = "bank_statement"
        elif "balance" in filename:
            doc_type = "balance_sheet"
        elif "payroll" in filename:
            doc_type = "payroll_report"
        elif "vendor" in filename or "agreement" in filename:
            doc_type = "vendor_agreement"
        elif "tax" in filename:
            doc_type = "tax_document"
        elif "invoice" in filename or "aging" in filename:
            doc_type = "invoice_aging"
        else:
            doc_type = "unknown"
            
        mock_response = {
            "file_path": file_path,
            "document_type": doc_type,
            "confidence": 0.95
        }
        
        return [ToolResult(
            name="document_classification",
            description="Document Classification Result",
            data=mock_response,
            source="Document Classifier Tool"
        )]
