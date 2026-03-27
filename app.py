"""
NHS Clinical Office Operations Tool
====================================
CLI tool for clinical office coordination: outpatient appointment scheduling,
theatre booking management, patient enquiry tracking, dictated letter workflow,
and clinic capacity reporting.

Built for the Clinical Office Coordinator role at Ashford & St Peter's Hospitals
NHS Foundation Trust — Upper GI and Bariatrics department.
"""

import argparse
import csv
import os
import sys
from datetime import datetime, timedelta
from collections import Counter

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")


def _load_csv(filename):
    path = os.path.join(DATA_DIR, filename)
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def cmd_appointments(args):
    """Show outpatient clinic appointment schedule and status."""
    rows = _load_csv("appointments.csv")
    if args.filter:
        rows = [r for r in rows if args.filter.lower() in r["clinic"].lower()
                or args.filter.lower() in r["consultant"].lower()]

    print(f"\n{'='*72}")
    print(f"  OUTPATIENT APPOINTMENT SCHEDULE — {datetime.now().strftime('%d %b %Y')}")
    print(f"{'='*72}")
    print(f"  {'Date':<12} {'Time':<7} {'Patient':<22} {'Clinic':<16} {'Status'}")
    print(f"  {'-'*12} {'-'*7} {'-'*22} {'-'*16} {'-'*12}")

    for r in rows:
        status_marker = ""
        if r["status"] == "DNA":
            status_marker = " [!]"
        elif r["status"] == "Cancelled":
            status_marker = " [X]"
        print(f"  {r['date']:<12} {r['time']:<7} {r['patient_name']:<22} {r['clinic']:<16} {r['status']}{status_marker}")

    total = len(rows)
    confirmed = sum(1 for r in rows if r["status"] == "Confirmed")
    dna = sum(1 for r in rows if r["status"] == "DNA")
    cancelled = sum(1 for r in rows if r["status"] == "Cancelled")
    print(f"\n  Total: {total} | Confirmed: {confirmed} | DNA: {dna} | Cancelled: {cancelled}")
    print()


def cmd_theatre(args):
    """Show theatre booking schedule and utilisation."""
    rows = _load_csv("theatre_bookings.csv")

    print(f"\n{'='*72}")
    print(f"  THEATRE BOOKING SCHEDULE — UGI / BARIATRICS")
    print(f"{'='*72}")
    print(f"  {'Date':<12} {'Theatre':<10} {'Surgeon':<18} {'Procedure':<22} {'Status'}")
    print(f"  {'-'*12} {'-'*10} {'-'*18} {'-'*22} {'-'*10}")

    for r in rows:
        print(f"  {r['date']:<12} {r['theatre']:<10} {r['surgeon']:<18} {r['procedure']:<22} {r['status']}")

    booked = sum(1 for r in rows if r["status"] == "Booked")
    completed = sum(1 for r in rows if r["status"] == "Completed")
    pending = sum(1 for r in rows if r["status"] == "Pending")
    print(f"\n  Total: {len(rows)} | Booked: {booked} | Completed: {completed} | Pending: {pending}")
    print()


def cmd_enquiries(args):
    """Show patient enquiry log and response tracking."""
    rows = _load_csv("patient_enquiries.csv")
    if args.status:
        rows = [r for r in rows if r["status"].lower() == args.status.lower()]

    print(f"\n{'='*72}")
    print(f"  PATIENT ENQUIRY LOG")
    print(f"{'='*72}")
    print(f"  {'Date':<12} {'Patient':<20} {'Channel':<10} {'Category':<20} {'Status':<10} {'Days'}")
    print(f"  {'-'*12} {'-'*20} {'-'*10} {'-'*20} {'-'*10} {'-'*5}")

    for r in rows:
        overdue = ""
        if r["status"] == "Open":
            received = datetime.strptime(r["date_received"], "%Y-%m-%d")
            days = (datetime.now() - received).days
            if days > 5:
                overdue = f" [OVERDUE {days}d]"
            else:
                overdue = f" {days}d"
        print(f"  {r['date_received']:<12} {r['patient_name']:<20} {r['channel']:<10} "
              f"{r['category']:<20} {r['status']:<10}{overdue}")

    open_count = sum(1 for r in rows if r["status"] == "Open")
    resolved = sum(1 for r in rows if r["status"] == "Resolved")
    print(f"\n  Total: {len(rows)} | Open: {open_count} | Resolved: {resolved}")
    print()


def cmd_letters(args):
    """Show dictated letter workflow status."""
    rows = _load_csv("dictated_letters.csv")

    print(f"\n{'='*72}")
    print(f"  DICTATED LETTER WORKFLOW")
    print(f"{'='*72}")
    print(f"  {'Dictated':<12} {'Consultant':<18} {'Patient':<20} {'Type':<16} {'Status':<12} {'Due'}")
    print(f"  {'-'*12} {'-'*18} {'-'*20} {'-'*16} {'-'*12} {'-'*12}")

    overdue_count = 0
    for r in rows:
        flag = ""
        if r["status"] != "Sent":
            due = datetime.strptime(r["due_date"], "%Y-%m-%d")
            if due < datetime.now():
                flag = " [OVERDUE]"
                overdue_count += 1
        print(f"  {r['dictated_date']:<12} {r['consultant']:<18} {r['patient_name']:<20} "
              f"{r['letter_type']:<16} {r['status']:<12} {r['due_date']}{flag}")

    pending = sum(1 for r in rows if r["status"] == "Pending")
    typed = sum(1 for r in rows if r["status"] == "Typed")
    sent = sum(1 for r in rows if r["status"] == "Sent")
    print(f"\n  Total: {len(rows)} | Pending: {pending} | Typed: {typed} | Sent: {sent} | Overdue: {overdue_count}")
    print()


def cmd_capacity(args):
    """Show clinic capacity and utilisation report."""
    appts = _load_csv("appointments.csv")
    theatres = _load_csv("theatre_bookings.csv")

    print(f"\n{'='*72}")
    print(f"  CLINIC CAPACITY & UTILISATION REPORT")
    print(f"{'='*72}")

    # Clinic utilisation
    clinic_counts = Counter(r["clinic"] for r in appts)
    clinic_confirmed = Counter(r["clinic"] for r in appts if r["status"] == "Confirmed")
    clinic_dna = Counter(r["clinic"] for r in appts if r["status"] == "DNA")

    print(f"\n  OUTPATIENT CLINICS:")
    print(f"  {'Clinic':<20} {'Total':<8} {'Confirmed':<12} {'DNA':<8} {'DNA Rate'}")
    print(f"  {'-'*20} {'-'*8} {'-'*12} {'-'*8} {'-'*10}")
    for clinic in sorted(clinic_counts):
        total = clinic_counts[clinic]
        confirmed = clinic_confirmed.get(clinic, 0)
        dna = clinic_dna.get(clinic, 0)
        dna_rate = f"{(dna/total)*100:.0f}%" if total > 0 else "0%"
        print(f"  {clinic:<20} {total:<8} {confirmed:<12} {dna:<8} {dna_rate}")

    # Theatre utilisation
    theatre_counts = Counter(r["theatre"] for r in theatres)
    theatre_booked = Counter(r["theatre"] for r in theatres if r["status"] == "Booked")

    print(f"\n  THEATRE UTILISATION:")
    print(f"  {'Theatre':<12} {'Total Sessions':<16} {'Booked':<10} {'Utilisation'}")
    print(f"  {'-'*12} {'-'*16} {'-'*10} {'-'*12}")
    for theatre in sorted(theatre_counts):
        total = theatre_counts[theatre]
        booked = theatre_booked.get(theatre, 0)
        util = f"{(booked/total)*100:.0f}%" if total > 0 else "0%"
        print(f"  {theatre:<12} {total:<16} {booked:<10} {util}")

    print()


def cmd_report(args):
    """Generate daily clinical office summary report."""
    appts = _load_csv("appointments.csv")
    theatres = _load_csv("theatre_bookings.csv")
    enquiries = _load_csv("patient_enquiries.csv")
    letters = _load_csv("dictated_letters.csv")

    print(f"\n{'='*72}")
    print(f"  DAILY CLINICAL OFFICE SUMMARY — {datetime.now().strftime('%d %b %Y')}")
    print(f"  Upper GI & Bariatrics, Ashford & St Peter's NHS Foundation Trust")
    print(f"{'='*72}")

    # Appointments summary
    today_appts = [r for r in appts if r["date"] == datetime.now().strftime("%Y-%m-%d")]
    print(f"\n  APPOINTMENTS TODAY: {len(today_appts)}")
    confirmed = sum(1 for r in today_appts if r["status"] == "Confirmed")
    dna = sum(1 for r in today_appts if r["status"] == "DNA")
    print(f"    Confirmed: {confirmed} | DNA: {dna}")

    # Open enquiries
    open_enq = [r for r in enquiries if r["status"] == "Open"]
    overdue_enq = []
    for r in open_enq:
        received = datetime.strptime(r["date_received"], "%Y-%m-%d")
        if (datetime.now() - received).days > 5:
            overdue_enq.append(r)
    print(f"\n  OPEN ENQUIRIES: {len(open_enq)} (Overdue >5d: {len(overdue_enq)})")
    for r in overdue_enq:
        days = (datetime.now() - datetime.strptime(r["date_received"], "%Y-%m-%d")).days
        print(f"    [!] {r['patient_name']} — {r['category']} — {days} days")

    # Pending letters
    pending_letters = [r for r in letters if r["status"] == "Pending"]
    overdue_letters = [r for r in pending_letters
                       if datetime.strptime(r["due_date"], "%Y-%m-%d") < datetime.now()]
    print(f"\n  DICTATED LETTERS PENDING: {len(pending_letters)} (Overdue: {len(overdue_letters)})")
    for r in overdue_letters:
        print(f"    [!] {r['consultant']} — {r['patient_name']} — due {r['due_date']}")

    # Theatre bookings this week
    upcoming_theatres = [r for r in theatres if r["status"] in ("Booked", "Pending")]
    print(f"\n  UPCOMING THEATRE SESSIONS: {len(upcoming_theatres)}")

    print(f"\n  Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"{'='*72}\n")


def main():
    parser = argparse.ArgumentParser(
        description="NHS Clinical Office Operations Tool — UGI/Bariatrics",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""\
Commands:
  appointments   View outpatient clinic appointment schedule
  theatre        View theatre booking schedule and utilisation
  enquiries      View patient enquiry log and response tracking
  letters        View dictated letter workflow status
  capacity       View clinic capacity and utilisation report
  report         Generate daily clinical office summary report
"""
    )
    sub = parser.add_subparsers(dest="command")

    p_appt = sub.add_parser("appointments", help="Outpatient appointment schedule")
    p_appt.add_argument("--filter", help="Filter by clinic or consultant name")

    p_theatre = sub.add_parser("theatre", help="Theatre booking schedule")

    p_enq = sub.add_parser("enquiries", help="Patient enquiry log")
    p_enq.add_argument("--status", help="Filter by status (Open/Resolved)")

    p_letters = sub.add_parser("letters", help="Dictated letter workflow")

    p_cap = sub.add_parser("capacity", help="Clinic capacity report")

    p_report = sub.add_parser("report", help="Daily summary report")

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return

    commands = {
        "appointments": cmd_appointments,
        "theatre": cmd_theatre,
        "enquiries": cmd_enquiries,
        "letters": cmd_letters,
        "capacity": cmd_capacity,
        "report": cmd_report,
    }
    commands[args.command](args)


if __name__ == "__main__":
    main()
