# ZephyrLink Customer Churn Analysis (Workora Data Analytics — Task 2)

End-to-end customer churn analysis on **5,000 simulated telecom customer accounts** (as of 30 Nov 2026) using **Python** (`pandas`, `numpy`, `matplotlib`) and a **4-page Power BI report**.

## Key Metrics
- **Overall Churn Rate:** 21.14% (1,057 / 5,000 accounts)
- **12-Month Monthly Churn Baseline:** 1.80% (646 left / 35,831 active-month-starts)
- **MRR (30 Nov 2026):** ₹37,59,785
- **MRR Lost (12 Months):** ₹6,40,954
- **ARPU:** ₹954
- **CLV (60% gross margin):** ₹31,733

## Key Findings
- **Contract type:** Month-to-month customers churn at **30.5%** (n = 2,769) compared to **6.0%** for two-year plans (n = 853).
- **Tenure risk:** Churned users leave early (median **5 months** vs **10 months** for active customers; 0–6 months reaches **31.3%**).
- **Contract × Payment overlap:** Month-to-month + Cash at store reaches **38%** (n = 448), whereas Two-year + UPI AutoPay is **4%** (n = 404).
- **Monthly trend:** Monthly churn stayed between **1.4% and 2.3%** with no clear upward or downward trend.

## Recommended Retention Tests
1. Offer a ₹50–₹100 discount to migrate month-to-month customers to 1-year contracts (measure 90-day churn).
2. Run 90-day onboarding calls for new signups (0–6 months is highest risk).
3. Incentivize cash payers to switch to UPI AutoPay.
4. Trigger senior-agent outreach after a second support ticket.
5. Proactively credit affected accounts during speed/outage incidents.

## Repository Structure
- `task_churn.py` — Data quality checks, monthly churn & MRR calculations, cohort summaries, and chart exports
- `data/zephyrlink_customers_nov2026.csv` — Customer-level dataset (5,000 accounts)
- `data/monthly_churn.csv` — Monthly churn and MRR summary table
- `powerbi/Deepak_Singh_Rathor_Workora_DataAnalytics_Task2.pbix` — Power BI report file
- `powerbi/Deepak_Singh_Rathor_Workora_DataAnalytics_Task2_Churn_Report.pdf` — 4-page exported report (`Overview`, `Who leaves`, `Action`, `Checks`)
- `charts/` — Exported PNG charts (`chart1_churn_by_contract.png`, `chart2_tenure_boxplot.png`, `chart3_churn_heatmap.png`, `chart4_monthly_churn.png`)

## Limitations & Caveats
- Snapshot data as of 30 Nov 2026 shows correlation, not causation.
- Segments such as contract type, tenure, and payment method overlap.
- CLV relies on an assumed 60% gross margin and current churn baseline.