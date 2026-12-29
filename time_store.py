"""Saving and loading shifts (replaces recordKeeper and save_records)."""

import csv
import io
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
DEFAULT_DB = FOLDER / "timesheet.db"
OLD_CSV = FOLDER / "temp-timesheetstorage.csv"
NAMES_FILE = FOLDER / "employee_names.txt"
DATE_FORMAT = "%Y-%m-%d  -  %H:%M:%S"
CSV_HEADERS = ["Employee Name:", "Clock In Time:", "Clock Out Time:", "Total Hours Worked:"]


@contextmanager
def connect(db_path):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        with conn:  # saves on success, undoes on error
            yield conn
    finally:
        conn.close()


def init_db(db_path=DEFAULT_DB, old_csv=OLD_CSV):
    """Create the database. The first time only, copy in the old CSV records."""
    first_run = not Path(db_path).exists()
    with connect(db_path) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS shifts (
            id INTEGER PRIMARY KEY,
            employee TEXT NOT NULL,
            name_key TEXT NOT NULL,
            clock_in TEXT NOT NULL,
            clock_out TEXT NOT NULL DEFAULT '',
            hours TEXT NOT NULL DEFAULT '')""")
        # One open shift per person, even if two browsers click at once.
        conn.execute("""CREATE UNIQUE INDEX IF NOT EXISTS one_open_shift
            ON shifts (name_key) WHERE clock_out = ''""")
        if first_run and old_csv and Path(old_csv).exists():
            with open(old_csv, newline="", encoding="utf-8-sig") as file:
                for row in csv.DictReader(file):
                    values = [(row.get(header) or "").strip() for header in CSV_HEADERS]
                    name, clock_in, clock_out, hours = values
                    if name and clock_in:
                        conn.execute(
                            "INSERT OR IGNORE INTO shifts (employee, name_key, clock_in, clock_out, hours) "
                            "VALUES (?, ?, ?, ?, ?)",
                            (name, name.casefold(), clock_in, clock_out, hours))


def employee_names(names_file=NAMES_FILE):
    if not Path(names_file).exists():
        return []
    lines = Path(names_file).read_text(encoding="utf-8-sig").splitlines()
    return [line.strip() for line in lines if line.strip()]


def get_shifts(db_path=DEFAULT_DB):
    with connect(db_path) as conn:
        return [dict(row) for row in conn.execute("SELECT * FROM shifts ORDER BY id")]


def clock_in(name, db_path=DEFAULT_DB, now=None):
    name = name.strip()
    if not name:
        raise ValueError("Please enter the employee's name first!")
    stamp = (now or datetime.now()).strftime(DATE_FORMAT)
    try:
        with connect(db_path) as conn:
            conn.execute("INSERT INTO shifts (employee, name_key, clock_in) VALUES (?, ?, ?)",
                         (name, name.casefold(), stamp))
    except sqlite3.IntegrityError:
        raise ValueError(f"{name} already has an active shift.") from None


def clock_out(name, db_path=DEFAULT_DB, now=None):
    name = name.strip()
    if not name:
        raise ValueError("Please enter the employee's name first.")
    now = (now or datetime.now()).replace(microsecond=0)
    with connect(db_path) as conn:
        shift = conn.execute("SELECT * FROM shifts WHERE name_key = ? AND clock_out = ''",
                             (name.casefold(),)).fetchone()
        if shift is None:
            raise ValueError(f"No active clock-in was found for {name}.")
        worked = now - datetime.strptime(shift["clock_in"], DATE_FORMAT)
        hours = f"{worked.total_seconds() / 3600:.2f}"
        conn.execute("UPDATE shifts SET clock_out = ?, hours = ? WHERE id = ?",
                     (now.strftime(DATE_FORMAT), hours, shift["id"]))
    return hours


def to_csv(shifts):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(CSV_HEADERS)
    for shift in shifts:
        name = shift["employee"]
        if name.startswith(("=", "+", "-", "@")):  # stop Excel running it as a formula
            name = "'" + name
        writer.writerow([name, shift["clock_in"], shift["clock_out"], shift["hours"]])
    return output.getvalue()
