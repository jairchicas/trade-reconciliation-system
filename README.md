# Trade Reconciliation & Exception Monitoring Dashboard

## Project Overview

This project builds a trade/cash reconciliation dashboard using Python, Pandas, Plotly, and Streamlit. The dashboard analyzes the BenchRec cash reconciliation dataset by grouping transactions by match ID, comparing A-side and B-side transaction amounts, and identifying matched and exception groups.

The goal of this project is to simulate a real-world financial operations workflow where transaction records are reviewed, matched, and monitored for reconciliation exceptions.

## Business Problem

Financial institutions need reconciliation systems to compare internal and external transaction records. These systems help identify matched transactions, unmatched records, amount differences, and exception groups that may require operational review.

A reconciliation dashboard helps operations and technology teams quickly monitor match rates, identify high-value exceptions, and prioritize records that need further investigation.

## Dashboard Preview

![Dashboard Preview](reports/figures/dashboard_preview.png)

## Exception Monitoring Preview

![Top Exceptions Preview](reports/figures/top_exceptions_preview.png)

## Key Results

* Total match groups: 56,074
* Matched groups: 49,633
* Exception groups: 6,441
* Match rate: 88.51%
* Dataset size: 149,854 transaction records

## Tools Used

* Python
* Pandas
* Plotly
* Streamlit
* Jupyter Notebook
* GitHub

## Project Structure

```text
trade-reconciliation-system/
├── app/
│   └── streamlit_app.py
├── data/
│   └── raw/
├── notebooks/
│   └── 01_data_exploration.ipynb
├── reports/
│   └── figures/
│       ├── dashboard_preview.png
│       └── top_exceptions_preview.png
├── src/
│   └── reconciliation_logic.py
├── README.md
├── requirements.txt
└── .gitignore
```

## Dataset

This project uses the BenchRec cash reconciliation dataset from Kaggle.

The raw dataset files are not included in this repository. To run the project, download the dataset from Kaggle and place the required CSV file inside:

```text
data/raw/
```

Required file:

```text
BenchRec_cash_v1.0_train.csv
```

## How to Run the Dashboard

1. Download or clone this repository.

2. Install the required Python packages:

```bash
pip install -r requirements.txt
```

3. Place the BenchRec training CSV file inside:

```text
data/raw/
```

4. Run the Streamlit dashboard:

```bash
streamlit run app/streamlit_app.py
```

5. Open the local Streamlit link in your browser:

```text
http://localhost:8501
```

## Reconciliation Logic

The dashboard groups transactions by `matchId`, calculates total A-side and B-side amounts, checks whether both sides exist, and measures the absolute amount difference between the two sides.

A match group is classified as:

* **Matched**: both sides exist and the amount difference is within the accepted tolerance.
* **Exception**: one side is missing or the amount difference is outside the accepted tolerance.

## Dashboard Features

* Key reconciliation metrics
* Match rate calculation
* Matched vs exception group chart
* Amount difference distribution
* Top exception groups table
* Filterable reconciliation results

## Resume Bullet

Built a Streamlit-based trade reconciliation dashboard using Python and Pandas to group 149K+ transaction records by match ID, compare A-side and B-side amounts, calculate an 88.51% match rate, and identify 6,441 exception groups for operational risk review.
