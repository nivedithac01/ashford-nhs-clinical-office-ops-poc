# NHS Clinical Office Operations Tool

CLI tool for clinical office coordination in an NHS Upper GI & Bariatrics department.

## Features

- **Outpatient Appointments** — View clinic appointment schedule with DNA/cancellation tracking
- **Theatre Bookings** — Manage theatre session schedule and utilisation
- **Patient Enquiries** — Track patient enquiries across email, phone, and post with overdue alerts
- **Dictated Letters** — Monitor dictated letter workflow and deadline compliance
- **Clinic Capacity** — View utilisation reports across clinics and theatres
- **Daily Report** — Generate a summary report for clinical office handover

## Usage

```bash
python app.py appointments [--filter CLINIC_OR_CONSULTANT]
python app.py theatre
python app.py enquiries [--status Open|Resolved]
python app.py letters
python app.py capacity
python app.py report
```

## Tests

```bash
pytest tests/ -q
```

## Built For

Clinical Office Coordinator role at Ashford & St Peter's Hospitals NHS Foundation Trust — Upper GI and Bariatrics department.
