"""Turn spreadsheet rows into human-readable, source-traceable content."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class ParsedSection:
    """A readable section of a worksheet with original row provenance."""

    worksheet_name: str
    text: str
    row_start: int
    row_end: int


class WorksheetParser:
    """Translate a dataframe into semantic row narratives rather than raw CSV."""

    def parse(self, worksheet_name: str, frame: pd.DataFrame) -> list[ParsedSection]:
        """Create coherent sections, preserving source rows for citations."""
        sections: list[ParsedSection] = []
        for index, row in frame.iterrows():
            values = [
                f"{column}: {str(value).strip()}"
                for column, value in row.items()
                if str(value).strip()
            ]
            if values:
                source_row = int(index) + 2  # Excel row 1 is the header.
                text = f"Worksheet: {worksheet_name}. Record {source_row}. " + "; ".join(values) + "."
                sections.append(ParsedSection(worksheet_name, text, source_row, source_row))
        return sections
