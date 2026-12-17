# Smart Booking - UI + API Automation (Microsoft Edge)

Dự án portfolio QA Automation sử dụng:
- Python + Pytest
- Requests cho API Automation
- Playwright Python chạy UI trên Microsoft Edge
- Tkinter cho Dashboard desktop
- OpenPyXL xuất báo cáo Excel

## Website được kiểm thử
- UI: https://www.saucedemo.com/ (website demo; tài khoản mẫu `standard_user` / `secret_sauce`)
- API: https://restful-booker.herokuapp.com/ (API demo công khai)

Chỉ kiểm thử các môi trường demo hoặc hệ thống bạn được phép kiểm thử.

## Cấu trúc
```text
Smart_Booking_UI_API_Automation/
├── app/dashboard.py
├── tests/test_api_booking.py
├── tests/test_ui_saucedemo.py
├── utils/excel_report.py
├── reports/
├── screenshots/
├── conftest.py
├── pytest.ini
├── requirements.txt
├── setup_windows.bat
└── run_dashboard.bat
```

## Cài đặt trên Windows (khuyến nghị)
1. Giải nén ZIP.
2. Mở thư mục gốc trong VS Code: File > Open Folder.
3. Nhấp đúp `setup_windows.bat` hoặc chạy trong Terminal:
   ```powershell
   .\setup_windows.bat
   ```
   Script tự tạo `.venv`, cài packages và cài Microsoft Edge cho Playwright. Không cần Activate môi trường ảo nên không bị PowerShell Execution Policy chặn.
4. Sau khi cài xong, nhấp đúp `run_dashboard.bat`, hoặc chạy:
   ```powershell
   .venv\Scripts\python.exe app\dashboard.py
   ```

## Chạy kiểm thử từ Dashboard
- `RUN ALL`: chạy API + UI.
- `RUN API`: chỉ chạy API tests.
- `RUN UI (EDGE)`: chỉ chạy UI tests và mở Microsoft Edge để thao tác.
- `OPEN EXCEL REPORT`: mở báo cáo sau khi đã chạy test.

## Chạy từ Terminal (tùy chọn)
```powershell
.venv\Scripts\python.exe -m pytest -m api -v
.venv\Scripts\python.exe -m pytest -m ui -v
.venv\Scripts\python.exe -m pytest -v
```

## Báo cáo
Sau mỗi lần chạy, Dashboard tạo `reports/automation_report.xlsx`:
- `Test Results`: loại test (API/UI), test case, PASS/FAIL/SKIP, thời gian và chi tiết.
- `Summary`: tổng số, Pass, Fail, Skip, Pass rate, số lượng API và UI.
- UI screenshot khi test thất bại được lưu trong `screenshots/`.

## Ghi chú quan trọng
- UI test cần Internet và Microsoft Edge được cài bởi Playwright. Nếu lệnh cài Edge thất bại, kiểm tra mạng rồi chạy lại `setup_windows.bat`.
- API demo công khai đôi khi chậm hoặc gián đoạn; kết quả test có thể thay đổi theo trạng thái dịch vụ.
- UI test chạy Edge ở chế độ có giao diện (`headless=False`) để bạn xem robot thao tác.
- Không cần chạy `Activate.ps1`; dùng trực tiếp Python trong `.venv`.
