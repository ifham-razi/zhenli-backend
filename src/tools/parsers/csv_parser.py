import pandas as pd
from src.tools.base import Tool, ToolResult

class CSVParser(Tool):
    def __init__(self):
        super().__init__(
            name="csv_parser",
            description="Extracts data from CSV files.",
            parameters=[
                {"name": "file_path", "type": "str", "description": "Path to the CSV file."},
                {"name": "delimiter", "type": "str", "description": "Delimiter used in the CSV file. Defaults to ','."}
            ]
        )

    async def api_function(self, **kwargs):
        file_path = kwargs.get('file_path')
        delimiter = kwargs.get('delimiter', ",")
        if not file_path:
            raise ValueError("file_path is required")
        try:
            df = pd.read_csv(file_path, sep=delimiter)
            
            # Convert to list of dicts
            data = df.to_dict(orient='records')
            
            return [ToolResult(
                name="csv_data",
                description=f"Extracted data from {file_path}",
                data=data,
                source=file_path
            )]
        except Exception as e:
            raise Exception(f"Failed to parse CSV file: {e}")
