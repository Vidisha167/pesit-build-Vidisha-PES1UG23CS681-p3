from datetime import timedelta
from pathlib import Path

import pandas as pd
from flask import Flask, render_template_string

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
SHIPMENTS_FILE = BASE_DIR / "p3_shipments.csv"
HOLIDAYS_FILE = BASE_DIR / "p3_holidays.txt"
REPORT_DATE = pd.Timestamp("2026-12-08 23:59:59")

REQUIRED_COLUMNS = {
    "shipment_id",
    "hub",
    "created_at",
    "promised_by",
    "delivered_at",
}

PAGE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Late Delivery Report</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px auto; padding: 0 18px;
               max-width: 1050px; color: #222; }
        h1 { margin-bottom: 6px; }
        .muted { color: #666; margin-top: 0; }
        table { border-collapse: collapse; width: 100%; margin-top: 24px; }
        th, td { border: 1px solid #ddd; padding: 12px; text-align: left; }
        th { background: #f2f2f2; }
        td.num { text-align: right; }
        tr:nth-child(even) { background: #fafafa; }
        .error { color: #a40000; background: #fff0f0; padding: 12px; }
        .note { margin-top: 22px; font-size: 14px; color: #555; }
    </style>
</head>
<body>
    <h1>Late Delivery Report</h1>
    <p class="muted">Report date: <strong>{{ report_date }}</strong></p>

    {% if error %}
        <p class="error">{{ error }}</p>
    {% else %}
        <table>
            <thead>
                <tr>
                    <th>Hub</th>
                    <th>Shipments due</th>
                    <th>Delivered on time</th>
                    <th>Breached</th>
                    <th>Breach percentage</th>
                </tr>
            </thead>
            <tbody>
                {% for row in rows %}
                <tr>
                    <td>{{ row.hub }}</td>
                    <td class="num">{{ row.due }}</td>
                    <td class="num">{{ row.on_time }}</td>
                    <td class="num">{{ row.breached }}</td>
                    <td class="num">{{ "%.1f"|format(row.breach_pct) }}%</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        <p class="note">
            Shipments are included when their adjusted promised deadline is on or
            before the report date. A shipment without a delivery timestamp by
            its deadline is counted as breached.
        </p>
    {% endif %}
</body>
</html>
"""


def load_holidays():
    """Read lines formatted as: HUB_CODE YYYY-MM-DD."""
    holidays = {}

    if not HOLIDAYS_FILE.exists():
        raise FileNotFoundError(f"Missing file: {HOLIDAYS_FILE.name}")

    with HOLIDAYS_FILE.open(encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()

            # Ignore blank lines and comments/headings.
            if not line or line.startswith("#"):
                continue

            parts = line.split()
            if len(parts) != 2:
                # Ignore a descriptive heading such as "Hub holidays (no deliveries)".
                continue

            hub, date_text = parts
            try:
                holiday_date = pd.Timestamp(date_text).date()
            except (ValueError, TypeError):
                # Non-data heading lines are ignored.
                continue

            holidays.setdefault(hub, set()).add(holiday_date)

    return holidays


def move_deadline_past_holidays(promised_by, hub, holidays):
    """
    If the promised deadline falls on a listed hub holiday, move it forward
    by whole days until it reaches a non-holiday. Keep the original time.
    """
    adjusted = promised_by
    hub_holidays = holidays.get(hub, set())

    while adjusted.date() in hub_holidays:
        adjusted += timedelta(days=1)

    return adjusted


def build_report():
    if not SHIPMENTS_FILE.exists():
        raise FileNotFoundError(f"Missing file: {SHIPMENTS_FILE.name}")

    shipments = pd.read_csv(SHIPMENTS_FILE)

    missing = REQUIRED_COLUMNS - set(shipments.columns)
    if missing:
        raise ValueError(
            "CSV is missing required column(s): " + ", ".join(sorted(missing))
        )

    if shipments["shipment_id"].duplicated().any():
        raise ValueError("shipment_id must be unique; duplicate IDs were found.")

    # Parse the ISO timestamps first, then explicitly support DD/MM/YYYY.
    # Explicit formats avoid interpreting 04/12/2026 as April 12.
    def parse_timestamp(value):
        if pd.isna(value) or str(value).strip() == "":
            return pd.NaT

        value = str(value).strip()
        parsed = pd.to_datetime(value, format="%Y-%m-%d %H:%M", errors="coerce")
        if pd.isna(parsed):
            parsed = pd.to_datetime(value, format="%d/%m/%Y %H:%M", errors="coerce")
        if pd.isna(parsed):
            parsed = pd.to_datetime(value, errors="coerce")
        return parsed

    shipments["promised_by"] = shipments["promised_by"].apply(parse_timestamp)
    shipments["delivered_at"] = shipments["delivered_at"].apply(parse_timestamp)

    if shipments["promised_by"].isna().any():
        raise ValueError("One or more promised_by values are missing or invalid.")

    holidays = load_holidays()

    shipments["adjusted_deadline"] = shipments.apply(
        lambda row: move_deadline_past_holidays(
            row["promised_by"], row["hub"], holidays
        ),
        axis=1,
    )

    # Only shipments whose adjusted deadline has passed by the end of
    # 2026-12-08 are part of this report.
    due = shipments[shipments["adjusted_deadline"] <= REPORT_DATE].copy()

    # Missing delivery timestamps, late deliveries, and deliveries after the
    # report cutoff are all breaches as of the report date.
    due["on_time"] = (
        due["delivered_at"].notna()
        & (due["delivered_at"] <= due["adjusted_deadline"])
        & (due["delivered_at"] <= REPORT_DATE)
    )
    due["breached"] = ~due["on_time"]

    # Keep hubs in the output even if a hub has no shipments due yet.
    rows = []
    for hub in sorted(shipments["hub"].dropna().unique()):
        hub_rows = due[due["hub"] == hub]
        due_count = len(hub_rows)
        on_time_count = int(hub_rows["on_time"].sum())
        breached_count = int(hub_rows["breached"].sum())
        breach_pct = (
            (breached_count / due_count) * 100 if due_count else 0.0
        )

        rows.append(
            {
                "hub": hub,
                "due": due_count,
                "on_time": on_time_count,
                "breached": breached_count,
                "breach_pct": breach_pct,
            }
        )

    # Worst hubs first; use hub name as a stable tie-breaker.
    rows.sort(key=lambda row: (-row["breach_pct"], row["hub"]))
    return rows


@app.route("/")
def index():
    try:
        rows = build_report()
        error = None
    except Exception as exc:
        rows = []
        error = str(exc)

    return render_template_string(
        PAGE,
        rows=rows,
        error=error,
        report_date=REPORT_DATE.date().isoformat(),
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
