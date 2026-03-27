"""Tests for NHS Clinical Office Operations Tool."""

import subprocess
import sys
import os

APP = os.path.join(os.path.dirname(__file__), "..", "app.py")


def _run(cmd):
    result = subprocess.run(
        [sys.executable, APP] + cmd,
        capture_output=True, text=True, timeout=30
    )
    return result


def test_appointments():
    r = _run(["appointments"])
    assert r.returncode == 0
    assert "OUTPATIENT APPOINTMENT SCHEDULE" in r.stdout
    assert "Confirmed" in r.stdout


def test_appointments_filter():
    r = _run(["appointments", "--filter", "UGI"])
    assert r.returncode == 0
    assert "UGI" in r.stdout


def test_theatre():
    r = _run(["theatre"])
    assert r.returncode == 0
    assert "THEATRE BOOKING SCHEDULE" in r.stdout
    assert "Booked" in r.stdout


def test_enquiries():
    r = _run(["enquiries"])
    assert r.returncode == 0
    assert "PATIENT ENQUIRY LOG" in r.stdout


def test_enquiries_filter():
    r = _run(["enquiries", "--status", "Open"])
    assert r.returncode == 0
    assert "Open" in r.stdout


def test_letters():
    r = _run(["letters"])
    assert r.returncode == 0
    assert "DICTATED LETTER WORKFLOW" in r.stdout


def test_capacity():
    r = _run(["capacity"])
    assert r.returncode == 0
    assert "CLINIC CAPACITY" in r.stdout


def test_report():
    r = _run(["report"])
    assert r.returncode == 0
    assert "DAILY CLINICAL OFFICE SUMMARY" in r.stdout
    assert "Upper GI & Bariatrics" in r.stdout
