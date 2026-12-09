SUBMIT
How to run
Run python -m pip install -r requirements.txt && python app.py from the repository root, then open http://127.0.0.1:5000.
Assumptions I made
- The report includes a shipment only when its promised deadline, after holiday adjustment, is on or before the end of 2026-12-08.
- If a promised deadline falls on a holiday listed for that hub, I move it forward one day at a time until it reaches a non-holiday, preserving the promised time.
- I use the supplied delivered_at value as the recorded delivery time. The holiday file adjusts promised deadlines; it does not rewrite or discard delivery timestamps.
- A shipment due by the report cutoff with no delivery timestamp is breached. A delivery after its adjusted deadline, or after the report cutoff, is also breached.
- Only dates explicitly listed in p3_holidays.txt are treated as holidays; I do not assume weekends are holidays.
- Breach percentage is breached / shipments due * 100. A hub with zero shipments due has a 0% breach rate.
One thing the AI got wrong and how I caught it
An initial generic approach could treat every missing delivered_at as a breach, even when its promised deadline is still in the future. I checked the report cutoff against the promised deadlines and made the app include only shipments due by the report date before classifying them.
One bug I hit and how I fixed it
The CSV contains timestamps in more than one format, including 2026-12-04 18:30 and 04/12/2026 18:30. Parsing with one fixed date format can fail. I used Pandas mixed-format parsing with invalid values surfaced as an error.
What I would do with more time
I would add automated tests for holiday deadline shifting, undelivered shipments, mixed timestamp formats, and zero-due hubs; then add filters and a downloadable CSV report.