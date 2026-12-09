Late Delivery Report
A small Flask app that reports delivery performance by hub for 2026-12-08.
Features
- Loads p3_shipments.csv and p3_holidays.txt from the repository directory.
- Calculates shipments due, delivered on time, breached shipments, and breach percentage per hub.
- Applies the listed hub holidays to promised deadlines.
- Sorts hubs by highest breach percentage first.
Requirements
- Python 3.9+
- Dependencies in requirements.txt
Run locally
From the repository root:
python -m pip install -r requirements.txt
python app.py
Open:

http://127.0.0.1:5000
Project files
.
├── app.py
├── p3_shipments.csv
├── p3_holidays.txt
├── requirements.txt
├── README.md
└── SUBMIT.md
Keep both data files in the same directory as app.py. The app resolves their locations relative to the script, not the current working directory.
Reporting assumptions
See [SUBMIT.md](SUBMIT.md) for the full assumptions and edge-case decisions.