import os
import sys
import subprocess
import threading
import queue
import xml.etree.ElementTree as ET
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
SCREENSHOTS = ROOT / "screenshots"
XML_REPORT = REPORTS / "junit_results.xml"
EXCEL_REPORT = REPORTS / "automation_report.xlsx"


class Dashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Web UI + API Automation | Microsoft Edge")
        self.root.geometry("1180x760")
        self.root.minsize(950, 620)
        self.events = queue.Queue()
        self.running = False
        self._style()
        self._build()
        self.root.after(100, self._poll_events)

    def _style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Treeview", rowheight=29, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        style.configure("Metric.TLabel", font=("Segoe UI", 19, "bold"))
        style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"))

    def _build(self):
        main = ttk.Frame(self.root, padding=16)
        main.pack(fill="both", expand=True)

        top = ttk.Frame(main)
        top.pack(fill="x")
        ttk.Label(top, text="QA AUTOMATION DASHBOARD", style="Title.TLabel").pack(side="left")
        ttk.Label(top, text="Browser: Microsoft Edge  |  Framework: Pytest + Playwright").pack(side="right")

        ttk.Label(
            main,
            text="SauceDemo UI testing + Restful Booker API testing • Excel reporting",
        ).pack(anchor="w", pady=(5, 14))

        controls = ttk.Frame(main)
        controls.pack(fill="x", pady=(0, 12))
        self.run_all = ttk.Button(controls, text="▶ RUN ALL", command=lambda: self.start("all"))
        self.run_api = ttk.Button(controls, text="RUN API", command=lambda: self.start("api"))
        self.run_ui = ttk.Button(controls, text="RUN UI (EDGE)", command=lambda: self.start("ui"))
        self.open_excel_btn = ttk.Button(controls, text="OPEN EXCEL REPORT", command=self.open_excel)
        for button in (self.run_all, self.run_api, self.run_ui, self.open_excel_btn):
            button.pack(side="left", padx=(0, 8))

        self.status = tk.StringVar(value="Ready")
        ttk.Label(controls, textvariable=self.status).pack(side="right")

        cards = ttk.Frame(main)
        cards.pack(fill="x", pady=(0, 12))
        self.metrics = {}
        for i, (key, label) in enumerate([
            ("total", "TOTAL"), ("passed", "PASSED"),
            ("failed", "FAILED"), ("rate", "PASS RATE")
        ]):
            card = ttk.LabelFrame(cards, text=label, padding=10)
            card.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
            value = tk.StringVar(value="0%" if key == "rate" else "0")
            self.metrics[key] = value
            ttk.Label(card, textvariable=value, style="Metric.TLabel").pack()
            cards.columnconfigure(i, weight=1)

        table_frame = ttk.LabelFrame(main, text="Test execution results", padding=8)
        table_frame.pack(fill="both", expand=True)
        cols = ("type", "case", "status", "duration", "details")
        self.table = ttk.Treeview(table_frame, columns=cols, show="headings")
        headings = {
            "type": "TYPE", "case": "TEST CASE", "status": "RESULT",
            "duration": "TIME (s)", "details": "DETAILS"
        }
        widths = {"type": 75, "case": 310, "status": 85, "duration": 90, "details": 500}
        for col in cols:
            self.table.heading(col, text=headings[col])
            self.table.column(col, width=widths[col], anchor="w")
        self.table.tag_configure("PASS", foreground="#16803c")
        self.table.tag_configure("FAIL", foreground="#c62828")
        self.table.tag_configure("SKIP", foreground="#9a6700")
        yscroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=yscroll.set)
        self.table.pack(side="left", fill="both", expand=True)
        yscroll.pack(side="right", fill="y")

        log_frame = ttk.LabelFrame(main, text="Live execution log", padding=8)
        log_frame.pack(fill="both", expand=False, pady=(12, 0))
        self.log = tk.Text(log_frame, height=8, wrap="word", font=("Consolas", 9))
        self.log.pack(fill="both", expand=True)
        self.log.insert("end", "Ready. Select RUN ALL, RUN API or RUN UI (EDGE).\n")
        self.log.configure(state="disabled")

    def log_line(self, text):
        self.log.configure(state="normal")
        self.log.insert("end", text)
        self.log.see("end")
        self.log.configure(state="disabled")

    def start(self, mode):
        if self.running:
            return
        self.running = True
        self._set_buttons("disabled")
        self.status.set("Running " + mode.upper() + " tests...")
        for row in self.table.get_children():
            self.table.delete(row)
        for key, var in self.metrics.items():
            var.set("0%" if key == "rate" else "0")
        self.log_line(f"\n========== START {mode.upper()} ==========\n")
        threading.Thread(target=self._run_pytest, args=(mode,), daemon=True).start()

    def _run_pytest(self, mode):
        REPORTS.mkdir(exist_ok=True)
        if XML_REPORT.exists():
            XML_REPORT.unlink()
        command = [sys.executable, "-m", "pytest", "-v", "--tb=short", f"--junitxml={XML_REPORT}"]
        if mode == "api":
            command += ["-m", "api"]
        elif mode == "ui":
            command += ["-m", "ui"]
        self.events.put(("log", "Command: " + " ".join(command) + "\n"))
        try:
            process = subprocess.Popen(
                command, cwd=ROOT, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                errors="replace", bufsize=1
            )
            for line in process.stdout:
                self.events.put(("log", line))
            exit_code = process.wait()
            results = self._read_junit()
            self.events.put(("results", results))
            self.events.put(("done", exit_code))
        except Exception as exc:
            self.events.put(("error", str(exc)))

    def _read_junit(self):
        if not XML_REPORT.exists():
            return []
        try:
            root = ET.parse(XML_REPORT).getroot()
            results = []
            for case in root.iter("testcase"):
                classname = case.attrib.get("classname", "")
                nodeid = case.attrib.get("name", "unnamed")
                test_type = "UI" if "test_ui_" in nodeid else "API"
                status, details = "PASS", "Test completed"
                failure = case.find("failure")
                error = case.find("error")
                skipped = case.find("skipped")
                if failure is not None:
                    status = "FAIL"
                    details = failure.attrib.get("message") or (failure.text or "Assertion failed").splitlines()[0]
                elif error is not None:
                    status = "FAIL"
                    details = error.attrib.get("message") or (error.text or "Test error").splitlines()[0]
                elif skipped is not None:
                    status = "SKIP"
                    details = skipped.attrib.get("message", "Skipped")
                results.append({
                    "type": test_type, "name": nodeid,
                    "description": nodeid.replace("_", " "),
                    "status": status,
                    "duration": float(case.attrib.get("time", 0)),
                    "details": str(details).splitlines()[0][:500],
                })
            return results
        except Exception as exc:
            self.events.put(("log", f"Could not parse JUnit XML: {exc}\n"))
            return []

    def _poll_events(self):
        try:
            while True:
                event, payload = self.events.get_nowait()
                if event == "log":
                    self.log_line(payload)
                elif event == "results":
                    self.show_results(payload)
                elif event == "done":
                    self.running = False
                    self._set_buttons("normal")
                    self.status.set("Completed" if payload == 0 else f"Finished with exit code {payload}")
                    self.log_line("\n========== FINISHED ==========\n")
                elif event == "error":
                    self.running = False
                    self._set_buttons("normal")
                    self.status.set("Error")
                    messagebox.showerror("Test execution error", payload)
        except queue.Empty:
            pass
        self.root.after(100, self._poll_events)

    def _set_buttons(self, state):
        for button in (self.run_all, self.run_api, self.run_ui):
            button.configure(state=state)

    def show_results(self, results):
        for row in self.table.get_children():
            self.table.delete(row)
        for result in results:
            self.table.insert(
                "", "end",
                values=(
                    result["type"], result["name"], result["status"],
                    f'{result["duration"]:.3f}', result["details"]
                ),
                tags=(result["status"],),
            )

        total = len(results)
        passed = sum(r["status"] == "PASS" for r in results)
        failed = sum(r["status"] == "FAIL" for r in results)
        self.metrics["total"].set(str(total))
        self.metrics["passed"].set(str(passed))
        self.metrics["failed"].set(str(failed))
        self.metrics["rate"].set(f"{(passed / total * 100):.1f}%" if total else "0%")

        from utils.excel_report import create_excel_report
        path = create_excel_report(results, EXCEL_REPORT)
        self.log_line(f"\nExcel report created: {path}\n")

    def open_excel(self):
        if not EXCEL_REPORT.exists():
            messagebox.showinfo("No report", "Run tests first to generate the Excel report.")
            return
        try:
            os.startfile(EXCEL_REPORT)
        except Exception as exc:
            messagebox.showerror("Cannot open Excel", str(exc))


if __name__ == "__main__":
    root = tk.Tk()
    Dashboard(root)
    root.mainloop()

