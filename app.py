import io
import sqlite3
from datetime import date

import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


DB_NAME = "clients.db"


st.set_page_config(
    page_title="AW Client Report Portal",
    layout="wide"
)


def money(value):
    return f"${value:,.2f}"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_name TEXT UNIQUE,
            age INTEGER,
            monthly_inflow REAL,
            monthly_outflow REAL,
            insurance_deductibles REAL,
            client_1_retirement REAL,
            client_2_retirement REAL,
            non_retirement REAL,
            trust_value REAL,
            liabilities REAL,
            report_date TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_client(data):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO clients (
            client_name,
            age,
            monthly_inflow,
            monthly_outflow,
            insurance_deductibles,
            client_1_retirement,
            client_2_retirement,
            non_retirement,
            trust_value,
            liabilities,
            report_date
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["client_name"],
        data["age"],
        data["monthly_inflow"],
        data["monthly_outflow"],
        data["insurance_deductibles"],
        data["client_1_retirement"],
        data["client_2_retirement"],
        data["non_retirement"],
        data["trust_value"],
        data["liabilities"],
        str(data["report_date"])
    ))

    conn.commit()
    conn.close()


def get_clients():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT client_name FROM clients ORDER BY client_name")
    clients = [row[0] for row in cursor.fetchall()]

    conn.close()
    return clients


def load_client(client_name):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM clients
        WHERE client_name = ?
    """, (client_name,))

    row = cursor.fetchone()
    conn.close()

    if not row:
        return None

    return {
        "id": row[0],
        "client_name": row[1],
        "age": row[2],
        "monthly_inflow": row[3],
        "monthly_outflow": row[4],
        "insurance_deductibles": row[5],
        "client_1_retirement": row[6],
        "client_2_retirement": row[7],
        "non_retirement": row[8],
        "trust_value": row[9],
        "liabilities": row[10],
        "report_date": row[11],
    }


def create_pdf(data):
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)

    width, height = letter

    pdf.setFont("Helvetica-Bold", 22)
    pdf.drawString(50, height - 50, "AW Client Report Portal")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, height - 80, f"Client: {data['client_name']}")
    pdf.drawString(50, height - 100, f"Report Date: {data['report_date']}")

    pdf.line(50, height - 120, width - 50, height - 120)

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, height - 155, "SACS Report")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(70, height - 185, f"Monthly Inflow: {money(data['monthly_inflow'])}")
    pdf.drawString(70, height - 205, f"Monthly Outflow: {money(data['monthly_outflow'])}")
    pdf.drawString(70, height - 225, f"Excess to Private Reserve: {money(data['excess_cashflow'])}")
    pdf.drawString(70, height - 245, f"Private Reserve Target: {money(data['private_reserve_target'])}")

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, height - 295, "TCC Report")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(70, height - 325, f"Client 1 Retirement: {money(data['client_1_retirement'])}")
    pdf.drawString(70, height - 345, f"Client 2 Retirement: {money(data['client_2_retirement'])}")
    pdf.drawString(70, height - 365, f"Non-Retirement Accounts: {money(data['non_retirement'])}")
    pdf.drawString(70, height - 385, f"Trust / Property Value: {money(data['trust_value'])}")
    pdf.drawString(70, height - 405, f"Grand Total: {money(data['grand_total'])}")
    pdf.drawString(70, height - 425, f"Liabilities: {money(data['liabilities'])}")
    pdf.drawString(70, height - 445, "Note: Liabilities are displayed separately, not subtracted from total assets.")

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, height - 500, "AI Insights")

    pdf.setFont("Helvetica", 11)

    y = height - 525

    for insight in data["insights"]:
        pdf.drawString(70, y, f"- {insight}")
        y -= 18

    pdf.line(50, 80, width - 50, 80)
    pdf.setFont("Helvetica", 9)
    pdf.drawString(50, 60, "Built by Ashwin Jass | AW Financial Tools")

    pdf.save()
    buffer.seek(0)

    return buffer


def generate_insights(
    monthly_inflow,
    monthly_outflow,
    excess_cashflow,
    private_reserve_target,
    grand_total,
    liabilities
):
    insights = []

    if excess_cashflow > 0:
        insights.append(
            f"Client has positive monthly cashflow of {money(excess_cashflow)}."
        )
    elif excess_cashflow == 0:
        insights.append(
            "Client is breaking even monthly with no excess cashflow."
        )
    else:
        insights.append(
            f"Client has negative monthly cashflow of {money(abs(excess_cashflow))}."
        )

    if private_reserve_target > 0 and excess_cashflow > 0:
        months_to_target = private_reserve_target / excess_cashflow
        insights.append(
            f"At the current excess cashflow rate, the reserve target could be reached in approximately {months_to_target:.1f} months."
        )

    if liabilities > grand_total:
        insights.append(
            "Liabilities exceed total displayed assets. Advisor review recommended."
        )
    elif liabilities > grand_total * 0.5:
        insights.append(
            "Liabilities are significant compared to total assets and should be monitored."
        )
    else:
        insights.append(
            "Liabilities appear manageable relative to the displayed asset base."
        )

    insights.append(
        "V1 intentionally uses manual balance entry because external integrations are out of scope for this assessment."
    )

    return insights


init_db()


if "logged_in" not in st.session_state:
    st.session_state.logged_in = False


if not st.session_state.logged_in:
    st.title("AW Client Report Portal")
    st.subheader("Advisor Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username == "advisor" and password == "demo123":
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Incorrect username or password")

    st.info("Demo login: advisor / demo123")
    st.stop()


st.sidebar.title("Client Information")

if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.rerun()


saved_clients = get_clients()

selected_client = st.sidebar.selectbox(
    "Load Saved Client",
    ["New Client"] + saved_clients
)

loaded = None

if selected_client != "New Client":
    loaded = load_client(selected_client)


client_name = st.sidebar.text_input(
    "Client Name",
    loaded["client_name"] if loaded else "Sample Client"
)

report_date = st.sidebar.date_input(
    "Report Date",
    date.today()
)

age = st.sidebar.number_input(
    "Age",
    min_value=0,
    max_value=120,
    value=int(loaded["age"]) if loaded else 35
)

st.sidebar.divider()
st.sidebar.subheader("SACS Inputs")

monthly_inflow = st.sidebar.number_input(
    "Monthly Inflow ($)",
    min_value=0.0,
    value=float(loaded["monthly_inflow"]) if loaded else 15000.0
)

monthly_outflow = st.sidebar.number_input(
    "Monthly Outflow ($)",
    min_value=0.0,
    value=float(loaded["monthly_outflow"]) if loaded else 12000.0
)

insurance_deductibles = st.sidebar.number_input(
    "Insurance Deductibles ($)",
    min_value=0.0,
    value=float(loaded["insurance_deductibles"]) if loaded else 3000.0
)

st.sidebar.divider()
st.sidebar.subheader("TCC Balances")

client_1_retirement = st.sidebar.number_input(
    "Client 1 Retirement ($)",
    min_value=0.0,
    value=float(loaded["client_1_retirement"]) if loaded else 11162.47
)

client_2_retirement = st.sidebar.number_input(
    "Client 2 Retirement ($)",
    min_value=0.0,
    value=float(loaded["client_2_retirement"]) if loaded else 126160.38
)

non_retirement = st.sidebar.number_input(
    "Non-Retirement Accounts ($)",
    min_value=0.0,
    value=float(loaded["non_retirement"]) if loaded else 189308.04
)

trust_value = st.sidebar.number_input(
    "Trust / Property Value ($)",
    min_value=0.0,
    value=float(loaded["trust_value"]) if loaded else 450000.0
)

liabilities = st.sidebar.number_input(
    "Liabilities ($)",
    min_value=0.0,
    value=float(loaded["liabilities"]) if loaded else 416050.07
)


excess_cashflow = monthly_inflow - monthly_outflow

private_reserve_target = (
    monthly_outflow * 6
) + insurance_deductibles

grand_total = (
    client_1_retirement
    + client_2_retirement
    + non_retirement
    + trust_value
)

reserve_progress = 0

if private_reserve_target > 0:
    reserve_progress = min(
        max(excess_cashflow / private_reserve_target, 0),
        1
    )


insights = generate_insights(
    monthly_inflow,
    monthly_outflow,
    excess_cashflow,
    private_reserve_target,
    grand_total,
    liabilities
)


client_data = {
    "client_name": client_name,
    "age": age,
    "monthly_inflow": monthly_inflow,
    "monthly_outflow": monthly_outflow,
    "insurance_deductibles": insurance_deductibles,
    "client_1_retirement": client_1_retirement,
    "client_2_retirement": client_2_retirement,
    "non_retirement": non_retirement,
    "trust_value": trust_value,
    "liabilities": liabilities,
    "report_date": report_date,
}


if st.sidebar.button("Save Client"):
    save_client(client_data)
    st.toast("Client saved successfully")


st.title("AW Client Report Portal")
st.subheader("Quarterly SACS & TCC Report Generator")
st.caption("Built by Ashwin Jass | AW Financial Tools")

st.divider()


sacs_html = f"""
<style>
.report {{
    font-family: Arial, sans-serif;
    text-align: center;
}}
.circle-row {{
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 35px;
    margin-top: 35px;
}}
.circle {{
    width: 250px;
    height: 250px;
    border-radius: 50%;
    color: white;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    box-shadow: 0 8px 22px rgba(0,0,0,0.18);
    border: 3px solid #1f2937;
}}
.green {{ background: #22c55e; }}
.red {{ background: #ef4444; }}
.blue {{ background: #3b82f6; }}
.label {{
    font-size: 26px;
    font-weight: 800;
    margin-bottom: 18px;
}}
.value {{
    background: white;
    color: #1f2937;
    padding: 8px 28px;
    border-radius: 4px;
    font-size: 28px;
    font-weight: 700;
}}
.arrow {{
    font-size: 55px;
    color: #6b7280;
    font-weight: 800;
}}
.note {{
    margin-top: 18px;
    font-size: 18px;
    color: #374151;
}}
</style>

<div class="report">
    <h2>Simple Automated Cashflow System (SACS)</h2>
    <h3>{client_name}</h3>

    <div class="circle-row">
        <div class="circle green">
            <div class="label">INFLOW</div>
            <div class="value">{money(monthly_inflow)}</div>
        </div>

        <div class="arrow">➜</div>

        <div class="circle red">
            <div class="label">OUTFLOW</div>
            <div class="value">{money(monthly_outflow)}</div>
        </div>

        <div class="arrow">➜</div>

        <div class="circle blue">
            <div class="label">PRIVATE<br>RESERVE</div>
            <div class="value">{money(excess_cashflow)}</div>
        </div>
    </div>

    <div class="note">
        Automated Transfer = Monthly Inflow - Monthly Outflow
    </div>
</div>
"""

components.html(sacs_html, height=430)

st.divider()


col1, col2, col3, col4 = st.columns(4)

col1.metric("Monthly Inflow", money(monthly_inflow))
col2.metric("Monthly Outflow", money(monthly_outflow))
col3.metric("Excess to Reserve", money(excess_cashflow))
col4.metric("Reserve Target", money(private_reserve_target))

st.progress(reserve_progress)
st.caption("Private Reserve Target Formula: (6 × Monthly Expenses) + Insurance Deductibles")

st.divider()


st.header("Financial Visuals")

chart1, chart2 = st.columns(2)

with chart1:
    cashflow_fig = go.Figure(
        data=[
            go.Bar(
                x=["Inflow", "Outflow", "Excess"],
                y=[monthly_inflow, monthly_outflow, excess_cashflow],
                text=[
                    money(monthly_inflow),
                    money(monthly_outflow),
                    money(excess_cashflow)
                ],
                textposition="auto"
            )
        ]
    )

    cashflow_fig.update_layout(
        title="Monthly Cashflow Breakdown",
        yaxis_title="Amount ($)",
        height=380
    )

    st.plotly_chart(cashflow_fig, use_container_width=True)


with chart2:
    asset_fig = go.Figure(
        data=[
            go.Pie(
                labels=[
                    "Client 1 Retirement",
                    "Client 2 Retirement",
                    "Non-Retirement",
                    "Trust / Property"
                ],
                values=[
                    client_1_retirement,
                    client_2_retirement,
                    non_retirement,
                    trust_value
                ],
                hole=0.45
            )
        ]
    )

    asset_fig.update_layout(
        title="Asset Allocation",
        height=380
    )

    st.plotly_chart(asset_fig, use_container_width=True)


st.divider()


tcc_html = f"""
<style>
.tcc {{
    font-family: Arial, sans-serif;
    text-align: center;
}}
.tcc-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 22px;
    margin-top: 25px;
}}
.bubble {{
    border: 2px solid #374151;
    border-radius: 50%;
    height: 165px;
    width: 165px;
    margin: auto;
    display: flex;
    flex-direction: column;
    justify-content: center;
    background: #f9fafb;
    font-weight: 700;
}}
.green-bubble {{
    background: #6b8e23;
    color: white;
}}
.box {{
    background: #4b5563;
    color: white;
    padding: 14px;
    border-radius: 6px;
    font-weight: bold;
}}
.liability {{
    background: #e5e7eb;
    padding: 18px;
    border-radius: 8px;
    font-weight: bold;
}}
</style>

<div class="tcc">
    <h2>Total Client Capital (TCC)</h2>

    <div class="tcc-grid">
        <div class="box">Client 1 Retirement<br>{money(client_1_retirement)}</div>
        <div class="box">Grand Total<br>{money(grand_total)}</div>
        <div class="box">Client 2 Retirement<br>{money(client_2_retirement)}</div>

        <div class="bubble green-bubble">Client<br>Age {age}</div>
        <div class="bubble">Trust / Property<br>{money(trust_value)}</div>
        <div class="bubble green-bubble">Spouse<br>Profile</div>

        <div class="bubble">Non-Retirement<br>{money(non_retirement)}</div>
        <div class="liability">Liabilities<br>{money(liabilities)}<br><small>Displayed separately</small></div>
        <div class="bubble">Private Reserve<br>{money(excess_cashflow)}</div>

        <div></div>
        <div class="box">Non-Retirement Total<br>{money(non_retirement)}</div>
        <div></div>
    </div>
</div>
"""

components.html(tcc_html, height=700)


st.divider()

st.header("AI Insights")

for insight in insights:
    st.info(insight)


st.divider()

st.header("Generate Report")

report_data = {
    "client_name": client_name,
    "report_date": report_date,
    "monthly_inflow": monthly_inflow,
    "monthly_outflow": monthly_outflow,
    "excess_cashflow": excess_cashflow,
    "private_reserve_target": private_reserve_target,
    "client_1_retirement": client_1_retirement,
    "client_2_retirement": client_2_retirement,
    "non_retirement": non_retirement,
    "trust_value": trust_value,
    "grand_total": grand_total,
    "liabilities": liabilities,
    "insights": insights,
}

pdf_file = create_pdf(report_data)
st.success("Report ready for download")
st.download_button(
    label="Download Quarterly PDF Report",
    data=pdf_file,
    file_name=f"{client_name.replace(' ', '_')}_quarterly_report.pdf",
    mime="application/pdf"
)

st.caption(
    "MVP note: V1 includes advisor login, saved clients, deterministic calculations, "
    "fixed-layout SACS/TCC previews, PDF generation, and AI-style financial insights."
)

st.divider()
st.caption("© 2026 AW Financial Tools | Built by Ashwin Jass")