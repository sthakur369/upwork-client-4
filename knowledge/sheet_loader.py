"""Load every worksheet from a public Google Spreadsheet export."""

from __future__ import annotations

import io
import re
from dataclasses import dataclass

import pandas as pd
import requests


GOOGLE_SHEET_PATTERN = re.compile(r"/spreadsheets/d/([a-zA-Z0-9_-]+)")


@dataclass(frozen=True)
class SpreadsheetData:
    """Data loaded from one public spreadsheet."""

    spreadsheet_name: str
    spreadsheet_id: str
    worksheets: dict[str, pd.DataFrame]


class GoogleSheetLoader:
    """Download a public Google Spreadsheet as one XLSX workbook."""

    def load(self, url: str) -> SpreadsheetData:
        """Return all non-empty worksheets from a shareable Google Sheets URL."""
        match = GOOGLE_SHEET_PATTERN.search(url)
        if not match:
            raise ValueError("That does not look like a Google Spreadsheet URL.")

        spreadsheet_id = match.group(1)
        export_url = (
            f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}/export?format=xlsx"
        )
        try:
            response = requests.get(export_url, timeout=30)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise ValueError(
                "Google could not export this spreadsheet. Confirm it is public or shared "
                "with 'Anyone with the link'."
            ) from exc

        try:
            workbook = pd.ExcelFile(io.BytesIO(response.content))
        except Exception as exc:
            raise ValueError(
                "The link did not return a readable spreadsheet. It may be private or invalid."
            ) from exc

        worksheets: dict[str, pd.DataFrame] = {}
        for sheet_name in workbook.sheet_names:
            frame = pd.read_excel(workbook, sheet_name=sheet_name, dtype=str).fillna("")
            frame.columns = [str(column).strip() for column in frame.columns]
            if not frame.empty and not frame.replace("", pd.NA).dropna(how="all").empty:
                worksheets[sheet_name] = frame

        if not worksheets:
            raise ValueError("No non-empty worksheets were found in this spreadsheet.")

        name = self._filename_from_headers(response.headers) or f"Spreadsheet {spreadsheet_id[:8]}"
        return SpreadsheetData(name, spreadsheet_id, worksheets)

    @staticmethod
    def _filename_from_headers(headers: requests.structures.CaseInsensitiveDict) -> str | None:
        """Extract a display name from the export response when Google provides one."""
        disposition = headers.get("content-disposition", "")
        match = re.search(r'filename="?([^";]+)', disposition)
        if not match:
            return None
        return match.group(1).removesuffix(".xlsx")
