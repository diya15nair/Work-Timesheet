# Employee Time Clock (website)

## Run it (Windows PowerShell)
    py -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    .venv\Scripts\python.exe app.py

## Run it (Mac or Linux)
    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python app.py

Then open http://127.0.0.1:5000. Press Ctrl+C to stop.

## Files
- app.py: web pages and buttons
- time_store.py: saving, clock in/out, CSV export
- templates/index.html: the page
- static/styles.css: colors and layout
- static/app.js: live clock
- employee_names.txt: dropdown names, one per line
- temp-timesheetstorage.csv: your old records, copied into timesheet.db on first run

## Before putting it on the internet
There is no login. Anyone who can open the page can clock anyone in or out and
download the timesheet. Add a login first.
