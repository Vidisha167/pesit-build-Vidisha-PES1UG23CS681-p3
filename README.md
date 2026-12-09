# Late Delivery Report

A Flask-based application that analyzes shipment delivery performance across hubs and identifies late or breached deliveries.

## Website Preview

![Late Delivery Report Website](screenshot/website_pic.png)

## Features

- Loads shipment and holiday data from `p3_shipments.csv` and `p3_holidays.txt`.
- Adjusts promised delivery deadlines based on hub-specific holidays.
- Calculates the following metrics for each hub:
  - Total shipments due
  - Shipments delivered on time
  - Breached shipments
  - Breach percentage
- Identifies undelivered shipments whose adjusted deadlines have passed.
- Sorts hubs by breach percentage in descending order.

## Tech Stack

- **Python 3.9+**
- **Flask** – Web application framework
- **Pandas** – Data loading, datetime handling, and data analysis

## Project Structure

```text
Late-Delivery-Report/
│
├── app.py
├── p3_shipments.csv
├── p3_holidays.txt
├── requirements.txt
├── README.md
├── SUBMIT.md
└── sreenshot/
    └── website_pic.png
```

## Installation & Setup

**1. Clone the repository**

```bash
git clone https://github.com/Vidisha167/pesit-build-Vidisha-PES1UG23CS681-p3.git
cd pesit-build-Vidisha-PES1UG23CS681-p3
```

**2. Install dependencies**

```bash
python -m pip install -r requirements.txt
```

**3. Run the application**

```bash
python app.py
```

**4. Open the application**

Navigate to:

```text
http://127.0.0.1:5000
```

## Input Files

| File | Description |
|---|---|
| `p3_shipments.csv` | Contains shipment details, promised deadlines, and delivery timestamps. |
| `p3_holidays.txt` | Contains hub-specific holidays used to adjust promised deadlines. |

Both input files must be present in the same directory as `app.py`.

The application resolves file paths relative to the script location.

## Reporting Logic

1. Adjust promised deadlines that fall on listed hub holidays.
2. Consider only shipments due on or before the reporting cutoff.
3. Classify shipments as delivered on time or breached.
4. Calculate the breach percentage for each hub.
5. Rank hubs by highest breach percentage first.

For detailed business rules, assumptions, and edge-case decisions, refer to [SUBMIT.md](SUBMIT.md).

---

**Author:** Vidisha Murali