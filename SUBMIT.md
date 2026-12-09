# P3 – Late Delivery Report

## 1. How to Run

Follow these steps to run the application locally.

**Step 1: Install dependencies**

```bash
python -m pip install -r requirements.txt
```

**Step 2: Start the application**

```bash
python app.py
```

**Step 3: Open in your browser**

Visit: http://127.0.0.1:5000

---

## 2. Assumptions & Business Rules

The following assumptions were made while implementing the late delivery report:

1. **Report Cutoff:** Only shipments whose adjusted promised deadline is on or before **December 8, 2026** are included.

2. **Holiday Adjustment:** If a promised deadline falls on a holiday listed for its hub, the deadline is moved forward one day at a time until a non-holiday is reached. The original promised time is preserved.

3. **Delivery Timestamps:** The supplied `delivered_at` value is treated as the actual recorded delivery time. Holiday adjustments apply only to promised deadlines.

4. **Undelivered Shipments:** A shipment due by the report cutoff with no delivery timestamp is classified as breached.

5. **Late Deliveries:** A shipment is classified as breached if it was delivered after its adjusted promised deadline or after the report cutoff.

6. **Holiday Calendar:** Only holidays explicitly listed in `p3_holidays.txt` are considered. Weekends are not automatically treated as holidays.

7. **Breach Percentage:** The breach rate is calculated as:

   `Breach Percentage = (Breached Shipments / Total Shipments Due) × 100`

   Hubs with zero shipments due are assigned a breach rate of 0%.

---

## 3. One Thing the AI Got Wrong & How I Caught It

An initial generic approach could classify every shipment with a missing `delivered_at` timestamp as breached, including shipments whose promised deadlines were still in the future.

I identified this issue by checking the report cutoff against the promised deadlines.

**Fix:** The application first filters shipments to include only those due on or before the report date. Breach classification is then performed on this filtered set.

---

## 4. One Bug I Encountered & How I Fixed It

**Problem:** The input CSV contained timestamps in multiple formats, for example:

- `2026-12-04 18:30`
- `04/12/2026 18:30`

Using a single fixed date format caused parsing failures for some records.

**Solution:** I used Pandas mixed-format datetime parsing and configured invalid timestamps to raise errors rather than silently accepting incorrect values.

---

## 5. What I Would Improve With More Time

Given additional development time, I would focus on:

- **Automated Testing:** Add test cases for holiday deadline adjustments, undelivered shipments, mixed timestamp formats, and hubs with zero due shipments.
- **Interactive Filtering:** Allow users to filter reports by hub, delivery status, and date.
- **Report Export:** Add an option to download the generated report as a CSV file.
- **Error Handling:** Improve validation and error messages for malformed input files and timestamps.

---

*End of Submission – P3 Late Delivery Report*