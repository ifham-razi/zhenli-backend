from src.tools.base import Tool, ToolResult
import os

class FileTypeDetector(Tool):
    def __init__(self):
        super().__init__(
            name="file_type_detector",
            description="Detects the file type of a document and suggests the parser to use.",
            parameters=[
                {"name": "file_path", "type": "str", "description": "Path to the document."}
            ]
        )

    async def api_function(self, **kwargs):
        file_path = kwargs.get('file_path', "")
        ext = os.path.splitext(file_path)[1].lower()
        
        parser_name = "unknown"
        file_type = "unknown"
        if ext == ".pdf":
            parser_name = "pdf_parser"
            file_type = "pdf"
        elif ext == ".csv":
            parser_name = "csv_parser"
            file_type = "csv"
        elif ext in [".xls", ".xlsx"]:
            parser_name = "excel_parser"
            file_type = "excel"
        elif ext in [".png", ".jpg", ".jpeg"]:
            parser_name = "ocr_parser"
            file_type = "image"
        else:
            parser_name = "unknown"
            file_type = ext.lstrip('.') if ext else "unknown"
            
        mock_response = {
            "file_path": file_path,
            "file_extension": ext,
            "file_type": file_type,
            "parser": parser_name,
            "recommended_parser": parser_name
        }
        
        return [ToolResult(
            name="file_type_detection",
            description="File Type Detection Result",
            data=mock_response,
            source="File Type Detector Tool"
        )]
