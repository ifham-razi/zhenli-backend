import pandas as pd
from src.tools.base import Tool, ToolResult

class ExcelParser(Tool):
    def __init__(self):
        super().__init__(
            name="excel_parser",
            description="Extracts data and tables from Excel (.xlsx, .xls) files.",
            parameters=[
                {"name": "file_path", "type": "str", "description": "Path to the Excel file."},
                {"name": "sheet_name", "type": "str", "description": "Optional name of the sheet to parse. Defaults to the first sheet."}
            ]
        )

    async def api_function(self, **kwargs):
        file_path = kwargs.get('file_path')
        sheet_name = kwargs.get('sheet_name', 0)
        if not file_path:
            raise ValueError("file_path is required")
        try:
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            
            # Convert to list of dicts for the LLM to easily process
            data = df.to_dict(orient='records')
            
            return [ToolResult(
                name="excel_data",
                description=f"Extracted data from {file_path}, sheet {sheet_name}",
                data=data,
                source=file_path
            )]
        except Exception as e:
            raise Exception(f"Failed to parse Excel file: {e}")
