from src.tools.base import Tool, ToolResult

class OCRParser(Tool):
    def __init__(self):
        super().__init__(
            name="ocr_parser",
            description="Extracts text from images using OCR. (Currently a placeholder using a simulated response).",
            parameters=[
                {"name": "file_path", "type": "str", "description": "Path to the image file."}
            ]
        )

    async def api_function(self, **kwargs):
        file_path = kwargs.get('file_path')
        if not file_path:
            raise ValueError("file_path is required")
        # In a real implementation, we would use pytesseract here.
        # For now, we simulate the output to satisfy the agent's expectation.
        simulated_text = f"[SIMULATED OCR OUTPUT for {file_path}]\nRevenue: 100000\nCOGS: 50000\nOPEX: 30000"
        
        return [ToolResult(
            name="ocr_text",
            description=f"Extracted text from {file_path} via OCR (Simulated)",
            data={"raw_text": simulated_text},
            source=file_path
        )]
