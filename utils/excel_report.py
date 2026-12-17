import os
import platform
from datetime import datetime
from typing import Any, Dict, List
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEFAULT_REPORT_PATH = os.path.join(ROOT_DIR, "reports", "automation_report.xlsx")


def create_excel_report(
    results: List[Dict[str, Any]],
    output_path: str = DEFAULT_REPORT_PATH,
    suite_name: str = "QA Automation Suite",
) -> str:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    wb = Workbook()

    ws_summary = wb.active
    ws_summary.title = "Summary"

    total = len(results)
    passed = sum(1 for r in results if str(r.get("status", "")).upper() in ("PASS", "PASSED"))
    failed = sum(1 for r in results if str(r.get("status", "")).upper() in ("FAIL", "FAILED"))
    pass_rate = f"{(passed / total * 100):.1f}%" if total > 0 else "0.0%"
    total_duration = round(sum(float(r.get("duration", 0) or 0) for r in results), 2)

    title_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
    pass_fill = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
    fail_fill = PatternFill(start_color="FCE4D6", end_color="FCE4D6", fill_type="solid")

    ws_summary["A1"] = "AUTOMATION TEST SUMMARY REPORT"
    ws_summary["A1"].font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
    ws_summary["A1"].fill = title_fill
    ws_summary.merge_cells("A1:B1")

    summary_rows = [
        ("Suite Name", suite_name),
        ("Generated At", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        ("Python Version", platform.python_version()),
        ("OS", f"{platform.system()} {platform.release()}"),
        ("Total Test Cases", total),
        ("Passed", passed),
        ("Failed", failed),
        ("Pass Rate", pass_rate),
        ("Total Duration (s)", total_duration),
    ]

    for idx, (label, value) in enumerate(summary_rows, start=3):
        c_label = ws_summary.cell(row=idx, column=1, value=label)
        c_val = ws_summary.cell(row=idx, column=2, value=value)
        c_label.font = Font(name="Calibri", size=11, bold=True)
        c_label.fill = header_fill
        c_val.font = Font(name="Calibri", size=11)
        if label == "Passed":
            c_val.fill = pass_fill
            c_val.font = Font(name="Calibri", size=11, bold=True, color="375623")
        elif label == "Failed" and failed > 0:
            c_val.fill = fail_fill
            c_val.font = Font(name="Calibri", size=11, bold=True, color="C00000")

    ws_summary.column_dimensions["A"].width = 24
    ws_summary.column_dimensions["B"].width = 36

    ws_details = wb.create_sheet(title="Details")
    headers = ["No.", "Type", "Test Case", "Status", "Duration (s)", "Details / Error", "Screenshot"]
    ws_details.append(headers)

    for col_idx in range(1, len(headers) + 1):
        cell = ws_details.cell(row=1, column=col_idx)
        cell.font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        cell.fill = title_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for i, item in enumerate(results, start=1):
        status_raw = str(item.get("status", "")).upper()
        status_norm = "PASS" if status_raw in ("PASS", "PASSED") else "FAIL"
        row_values = [
            i,
            item.get("type", "GENERAL"),
            item.get("name", ""),
            status_norm,
            round(float(item.get("duration", 0) or 0), 3),
            item.get("details", ""),
            item.get("screenshot", ""),
        ]
        ws_details.append(row_values)

        status_cell = ws_details.cell(row=i + 1, column=4)
        status_cell.alignment = Alignment(horizontal="center")
        if status_norm == "PASS":
            status_cell.fill = pass_fill
            status_cell.font = Font(name="Calibri", size=11, bold=True, color="375623")
        else:
            status_cell.fill = fail_fill
            status_cell.font = Font(name="Calibri", size=11, bold=True, color="C00000")

    widths = {
        "A": 8,
        "B": 12,
        "C": 38,
        "D": 12,
        "E": 15,
        "F": 55,
        "G": 35,
    }
    for col_letter, width in widths.items():
        ws_details.column_dimensions[col_letter].width = width

    wb.save(output_path)
    return output_path
