# AW Client Report Portal

## Overview

The AW Client Report Portal is a Streamlit-based financial reporting MVP designed for advisors to generate quarterly SACS (Simple Automated Cashflow System) and TCC (Total Client Capital) reports.

The application focuses on deterministic financial calculations, client management, and visual financial reporting workflows as outlined in the provided PRD.

---

## Features

### Authentication

* Advisor login system
* Session-based access control
* Logout functionality

### Client Management

* Save client profiles locally using SQLite
* Load previously saved clients
* Manual financial data entry workflow

### SACS Reporting

* Monthly inflow tracking
* Monthly outflow tracking
* Excess cashflow calculation
* Private reserve target calculation

### TCC Reporting

* Retirement asset overview
* Non-retirement asset overview
* Trust and property tracking
* Liability separation and analysis

### Financial Visualizations

* Monthly cashflow bar charts
* Asset allocation donut charts
* Financial summary dashboards

### AI-Style Insights

* Automated financial observations
* Reserve target analysis
* Liability monitoring insights

### PDF Export

* Downloadable quarterly financial report generation

---

## Tech Stack

* Python
* Streamlit
* SQLite
* Pandas
* Plotly
* FPDF

---

## Project Structure

```text
sacs_ai_app/
│
├── app.py
├── clients.db
├── requirements.txt
├── README.md
└── venv/
```

---

## Installation

### 1. Clone or Extract Project

Open the project folder in Visual Studio Code.

### 2. Create Virtual Environment

```bash
python -m venv venv
```

### 3. Activate Virtual Environment

#### Windows

```bash
venv\Scripts\activate
```

#### Mac/Linux

```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Running the Application

Start the Streamlit server:

```bash
streamlit run app.py
```

The application will open locally in your browser.

---

## Login Credentials

```text
Username: admin
Password: admin123


advisor / demo123
```

---

## Design Decisions

This MVP intentionally prioritizes:

* deterministic financial calculations,
* manual advisor workflows,
* rapid report generation,
* and simplified client management.

External integrations such as Schwab, RightCapital, Zillow, and Canva export were intentionally left out of scope for V1 based on the PRD requirements and assessment time constraints.

---

## Future Improvements

Potential future enhancements include:

* production-grade PDF styling,
* Canva export integration,
* cloud database support,
* historical quarterly report tracking,
* advisor account management,
* and live financial API integrations.

---

## Author

Ashwin Jass

Built as part of an AI Engineer technical assessment.
