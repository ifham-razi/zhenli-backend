"""PDF document parser tool."""

from src.tools.base import Tool, ToolResult


class PDFParser(Tool):
    """Parse PDF documents and extract structured text content."""

    def __init__(self):
        super().__init__(
            name="pdf_parser",
            description="Parse a PDF document and extract its text content as structured data.",
            parameters=[
                {
                    "name": "file_path",
                    "type": "str",
                    "description": "Path to the PDF file to parse"
                },
                {
                    "name": "pages",
                    "type": "str",
                    "description": "Page range to parse (e.g. '1-5', 'all'). Default: 'all'"
                }
            ]
        )

    async def api_function(self, **kwargs) -> list[ToolResult]:
        """Parse a PDF and return extracted text as ToolResult objects."""
        file_path = kwargs.get("file_path")
        pages = kwargs.get("pages", "all")
        
        if not file_path:
            raise ValueError("file_path is required")

        try:
            import pdfplumber
        except ImportError:
            raise ImportError("pdfplumber is required for PDF parsing. Install with: pip install pdfplumber")

        results = []
        with pdfplumber.open(file_path) as pdf:
            # Determine page range
            if pages == "all":
                page_list = range(len(pdf.pages))
            else:
                # Parse range like "1-5"
                parts = pages.split("-")
                start = int(parts[0]) - 1  # Convert to 0-indexed
                end = int(parts[1]) if len(parts) > 1 else start + 1
                page_list = range(start, end)

            for page_idx in page_list:
                if page_idx >= len(pdf.pages):
                    break
                page = pdf.pages[page_idx]
                text = page.extract_text() or ""

                # Also try to extract tables
                tables = page.extract_tables()

                result_data = {
                    "page_number": page_idx + 1,
                    "text": text,
                    "tables": tables,
                    "width": page.width,
                    "height": page.height,
                }

                results.append(ToolResult(
                    name=f"pdf_page_{page_idx + 1}",
                    description=f"Content from page {page_idx + 1} of {file_path}",
                    data=result_data,
                    source=file_path
                ))

        return results
