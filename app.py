"""
SubTrack - Personal Subscription Manager
Run with:  streamlit run app.py
"""

from datetime import date, timedelta

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from database import (
    create_tables, add_subscription, get_all_subscriptions,
    update_subscription, update_status, delete_subscription,
    get_budget, save_budget,
)
from utils import (
    add_monthly_cost, add_days_left, get_active, total_monthly,
    budget_summary, rupees,
)

# ------------------------------------------------------------------ SETUP
# This must be the first Streamlit command in the file.
st.set_page_config(page_title="SubTrack", page_icon="💳", layout="wide")

create_tables()  # makes sure the database and tables exist

CATEGORIES = ["Entertainment", "Education", "Shopping", "Music", "Software","Gaming", "Other"]
CYCLES = ["Monthly", "Yearly"]
STATUSES = ["Active", "Inactive"]
CHART_COLORS = ["#6C63FF", "#F59E0B", "#10B981", "#EF4444", "#3B82F6", "#EC4899"]
PAGE_OPTIONS = ["Overview", "Add subscription", "Subscriptions", "Spending insights", "Renewals"]

# Shared visual system for the app.
st.markdown(
    """
    <style>
    :root {
        --ink: #172033;
        --muted: #68738A;
        --violet: #7061E8;
        --line: #E8EAF2;
        --surface: #FFFFFF;
    }
    .stApp {
        background:
            radial-gradient(ellipse at 86% 0%, rgba(119, 101, 238, 0.08), transparent 28%),
            #F6F7FB;
        color: var(--ink);
    }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stMainBlockContainer"] { padding-top: 2.25rem; padding-bottom: 3rem; }
    h1, h2, h3 { color: var(--ink); letter-spacing: -0.035em; }
    h2 { margin-top: 1.35rem; }
    p, [data-testid="stCaptionContainer"] { color: var(--muted); }
    [data-testid="stSidebar"] {
        background: linear-gradient(165deg, #171A35 0%, #23264B 58%, #302B64 100%);
        border-right: 1px solid rgba(255,255,255,0.08);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        color: #D7D9EC;
    }
    [data-testid="stSidebar"] h1 {
        color: #FFFFFF;
        letter-spacing: -0.045em;
    }
    [data-testid="stSidebar"] [role="radiogroup"] { gap: 0.35rem; }
    [data-testid="stSidebar"] [role="radiogroup"] label {
        border: 1px solid transparent;
        border-radius: 12px;
        padding: 0.48rem 0.65rem;
        transition: background 160ms ease, border-color 160ms ease;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background: rgba(255,255,255,0.08);
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background: linear-gradient(100deg, rgba(125,110,255,0.34), rgba(125,110,255,0.13));
        border-color: rgba(177,168,255,0.28);
    }
    [data-testid="stMetric"] {
        position: relative;
        overflow: hidden;
        background: linear-gradient(145deg, #FFFFFF 0%, #FBFAFF 100%);
        border: 1px solid var(--line);
        border-top: 3px solid #8172F1;
        padding: 17px 19px;
        border-radius: 16px;
        box-shadow: 0 8px 24px rgba(34, 39, 78, 0.055);
        transition: transform 160ms ease, box-shadow 160ms ease;
    }
    [data-testid="stMetric"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 28px rgba(34, 39, 78, 0.10);
    }
    [data-testid="stMetricLabel"] p {
        color: var(--muted) !important;
        font-size: 0.83rem;
        font-weight: 600;
    }
    [data-testid="stMetricValue"] { color: var(--ink) !important; font-weight: 750; }
    [data-testid="stMetricDelta"] { font-size: 0.8rem; }
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: var(--line) !important;
        border-radius: 16px !important;
    }
    .stButton > button {
        border: 0;
        border-radius: 10px;
        padding: 0.55rem 1.05rem;
        background: linear-gradient(110deg, #6D5CE7, #8B67E9);
        color: #FFFFFF !important;
        font-weight: 650;
        box-shadow: 0 5px 13px rgba(109,92,231,0.22);
        transition: transform 150ms ease, box-shadow 150ms ease;
    }
    .stButton > button * { color: #FFFFFF !important; }
    .stButton > button:hover {
        color: #FFFFFF !important;
        border: 0;
        transform: translateY(-1px);
        box-shadow: 0 8px 18px rgba(109,92,231,0.3);
    }
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input,
    [data-testid="stDateInput"] input,
    [data-testid="stSelectbox"] [data-baseweb="select"] > div {
        border-radius: 10px;
        border-color: #DFE2ED;
    }
    [data-testid="stDataFrame"], [data-testid="stTable"] {
        border: 1px solid var(--line);
        border-radius: 13px;
        overflow: hidden;
        background: var(--surface);
    }
    [data-testid="stAlert"] { border-radius: 12px; }
    [data-testid="stProgressBar"] > div > div {
        background: linear-gradient(90deg, #6D5CE7, #BD71E7);
        border-radius: 999px;
    }
    .page-hero {
        position: relative;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1rem;
        overflow: hidden;
        margin: 0.1rem 0 1.7rem;
        padding: 1.55rem 1.8rem;
        border: 1px solid rgba(255,255,255,0.16);
        border-radius: 20px;
        background: linear-gradient(112deg, #26274E 0%, #5144A3 58%, #825DCC 100%);
        box-shadow: 0 14px 32px rgba(61, 52, 126, 0.18);
        color: #FFFFFF;
    }
    .page-hero::after {
        content: "";
        position: absolute;
        width: 230px;
        height: 230px;
        right: 7%;
        top: -145px;
        border: 1px solid rgba(255,255,255,0.14);
        border-radius: 50%;
        box-shadow: 0 0 0 28px rgba(255,255,255,0.035), 0 0 0 57px rgba(255,255,255,0.025);
        pointer-events: none;
    }
    .page-hero .eyebrow {
        margin-bottom: 0.42rem;
        color: #D8D2FF;
        font-size: 0.68rem;
        font-weight: 750;
        letter-spacing: 0.16em;
    }
    .page-hero h1 {
        margin: 0;
        color: #FFFFFF;
        font-size: clamp(1.65rem, 3vw, 2.25rem);
        font-weight: 750;
        letter-spacing: -0.045em;
    }
    .page-hero p {
        max-width: 650px;
        margin: 0.42rem 0 0;
        color: #E0DDF5;
        font-size: 0.95rem;
    }
    .page-hero .hero-mark {
        z-index: 1;
        display: grid;
        width: 54px;
        height: 54px;
        flex: 0 0 54px;
        place-items: center;
        border: 1px solid rgba(255,255,255,0.24);
        border-radius: 16px;
        background: rgba(255,255,255,0.13);
        font-size: 1.65rem;
        backdrop-filter: blur(8px);
    }
    @media (max-width: 640px) {
        [data-testid="stMainBlockContainer"] { padding: 1.3rem 1rem 2rem; }
        .page-hero { padding: 1.25rem; border-radius: 16px; }
        .page-hero .hero-mark { width: 44px; height: 44px; flex-basis: 44px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------- HELPERS
def load_data():
    """Read all subscriptions and add the calculated columns."""
    df = get_all_subscriptions()
    df = add_monthly_cost(df)
    df = add_days_left(df)
    return df


def flash(kind, text):
    """Save a message that will be shown after the page reloads."""
    st.session_state["flash"] = (kind, text)


def show_flash():
    """Show (and then forget) a saved message."""
    if "flash" in st.session_state:
        kind, text = st.session_state.pop("flash")
        if kind == "success":
            st.success(text)
        elif kind == "warning":
            st.warning(text)
        else:
            st.error(text)


def table_for_display(df):
    """Choose and rename the columns shown to the user."""
    table = df[["id", "name", "category", "amount", "billing_cycle",
                "monthly_cost", "start_date", "renewal_date", "status"]].copy()
    table["monthly_cost"] = table["monthly_cost"].round(2)
    table.columns = ["ID", "Name", "Category", "Amount (₹)", "Billing",
                     "Monthly Cost (₹)", "Start Date", "Renewal Date", "Status"]
    return table


def show_page_header(title, description):
    """Render a consistent, compact hero at the top of each page."""
    st.markdown(
        f"""
        <div class="page-hero">
            <div>
                <div class="eyebrow">SUBTRACK &nbsp; / &nbsp; SUBSCRIPTIONS</div>
                <h1>{title}</h1>
                <p>{description}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def navigate_to(page):
    """Select a page through the sidebar navigation callback."""
    st.session_state["navigation"] = page


# -------------------------------------------------------------- 1. DASHBOARD
def show_dashboard():
    show_page_header(
        "Your subscriptions, at a glance",
        "Track monthly costs, stay ahead of renewals, and keep your budget on course.",
    )

    df = load_data()
    active = get_active(df)

    monthly_spent = total_monthly(df)
    yearly_spent = monthly_spent * 12
    budget = get_budget()
    remaining, percent = budget_summary(budget, monthly_spent)

    st.subheader("Quick actions")
    action_cols = st.columns(4)
    action_cols[0].button(
        "Add a subscription", use_container_width=True, key="overview_add",
        on_click=navigate_to, args=("Add subscription",),
    )
    action_cols[1].button(
        "Manage subscriptions", use_container_width=True, key="overview_manage",
        on_click=navigate_to, args=("Subscriptions",),
    )
    action_cols[2].button(
        "View renewals", use_container_width=True, key="overview_renewals",
        on_click=navigate_to, args=("Renewals",),
    )
    action_cols[3].button(
        "Spending insights", use_container_width=True, key="overview_insights",
        on_click=navigate_to, args=("Spending insights",),
    )

    st.subheader("Monthly overview")
    c1, c2, c3 = st.columns(3)
    c1.metric("Active subscriptions", len(active))
    c2.metric("Monthly spend", rupees(monthly_spent))
    c3.metric("Estimated annual spend", rupees(yearly_spent))

    renewal_window = st.selectbox(
        "Renewal window",
        [7, 14, 30, 60, 90],
        index=2,
        format_func=lambda days: f"Next {days} days",
    )
    upcoming = active[(active["days_left"] >= 0) & (active["days_left"] <= renewal_window)]
    c4, c5, c6 = st.columns(3)
    c4.metric(f"Renewals in {renewal_window} days", len(upcoming))
    c5.metric("Monthly budget", rupees(budget))
    c6.metric("Budget remaining", rupees(remaining))

    st.divider()
    budget_col, category_col = st.columns([1, 1.35])

    with budget_col:
        st.subheader("Monthly budget")
        if budget <= 0:
            st.caption("Set a monthly limit to keep an eye on recurring costs.")
        else:
            st.write(f"{rupees(monthly_spent)} spent of {rupees(budget)}")
            st.progress(int(min(percent, 100)))
            if monthly_spent > budget:
                st.warning(f"Over budget by {rupees(monthly_spent - budget)}.")
            else:
                st.success(f"{rupees(remaining)} left in your monthly budget.")

        new_budget = st.number_input(
            "Monthly limit (₹)",
            min_value=0.0,
            value=float(budget),
            step=100.0,
            format="%.2f",
            key="overview_budget_input",
        )
        if st.button("Save budget", key="overview_save_budget"):
            save_budget(float(new_budget))
            flash("success", f"Monthly budget updated to {rupees(new_budget)}.")
            st.rerun()

    with category_col:
        st.subheader("Spend by category")
        if active.empty:
            st.caption("Add an active subscription to see your category breakdown.")
        else:
            category_spend = (
                active.groupby("category")["monthly_cost"]
                .sum()
                .sort_values(ascending=True)
                .rename("Monthly equivalent (₹)")
            )
            st.bar_chart(category_spend, height=260)

    st.divider()
    renewals_col, recent_col = st.columns([1, 1])

    with renewals_col:
        st.subheader("Coming up")
        if upcoming.empty:
            st.caption(f"No renewals in the next {renewal_window} days.")
        else:
            renewal_preview = upcoming.sort_values("days_left").head(5)[
                ["name", "renewal_date", "days_left", "amount"]
            ].copy()
            renewal_preview.columns = ["Subscription", "Renewal date", "Days left", "Amount (₹)"]
            st.dataframe(renewal_preview, hide_index=True)
            st.button(
                "See all renewals",
                key="overview_all_renewals",
                on_click=navigate_to,
                args=("Renewals",),
            )

    with recent_col:
        st.subheader("Recently added")
        if df.empty:
            st.info("No subscriptions yet. Add one to start tracking recurring costs.")
        else:
            recent = df[["name", "category", "monthly_cost", "status"]].head(5).copy()
            recent["monthly_cost"] = recent["monthly_cost"].map(rupees)
            recent.columns = ["Subscription", "Category", "Monthly cost", "Status"]
            st.dataframe(recent, hide_index=True)


# ------------------------------------------------------ 2. ADD SUBSCRIPTION
def show_add_subscription():
    show_page_header(
        "Add a subscription",
        "Save the price, billing schedule, and next renewal date.",
    )

    st.subheader("Subscription details")
    name = st.text_input("Service name", placeholder="e.g. Netflix")

    col1, col2 = st.columns(2)
    category = col1.selectbox("Category", CATEGORIES)
    amount = col2.number_input("Amount (₹)", min_value=0.0, step=10.0, format="%.2f")

    billing = st.radio("Billing cycle", CYCLES, horizontal=True)

    col3, col4 = st.columns(2)
    start = col3.date_input("Start date", value=date.today(),
                            min_value=date(2000, 1, 1), max_value=date(2100, 12, 31))
    renewal = col4.date_input("Renewal date", value=date.today() + timedelta(days=30),
                              min_value=date(2000, 1, 1), max_value=date(2100, 12, 31))

    status = st.radio("Status", STATUSES, horizontal=True)

    if st.button("Save subscription"):
        clean_name = name.strip()
        if clean_name == "":
            st.error("Enter a service name to continue.")
        elif amount <= 0:
            st.error("Amount must be greater than 0.")
        elif renewal < start:
            st.error("Renewal date cannot be before the start date.")
        else:
            add_subscription(clean_name, category, float(amount), billing,
                             start, renewal, status)
            st.success(f"{clean_name} has been added.")


# ------------------------------------------------- 3. MANAGE SUBSCRIPTIONS
def show_manage_subscriptions():
    show_page_header(
        "Your subscriptions",
        "Search and update the services you pay for.",
    )

    df = load_data()
    if df.empty:
        st.info("No subscriptions yet. Add one to see it here.")
        return

    # ---- Search and filters
    st.subheader("All subscriptions")
    col1, col2 = st.columns(2)
    search = col1.text_input("Search subscriptions")
    category_filter = col2.selectbox("Category", ["All"] + CATEGORIES)
    show_inactive = st.checkbox("Include inactive", value=True)

    filtered = df.copy()
    if search.strip() != "":
        filtered = filtered[filtered["name"].str.contains(search.strip(), case=False, na=False)]
    if category_filter != "All":
        filtered = filtered[filtered["category"] == category_filter]
    if not show_inactive:
        filtered = filtered[filtered["status"] == "Active"]

    st.caption(f"{len(filtered)} of {len(df)} subscriptions")
    if filtered.empty:
        st.warning("No subscriptions match those filters.")
        return
    st.dataframe(table_for_display(filtered), hide_index=True)

    st.divider()

    # ---- Choose one subscription to work with
    st.subheader("Edit subscription")
    names = dict(zip(df["id"].tolist(), df["name"].tolist()))
    sub_id = int(st.selectbox("Select a subscription",
                              filtered["id"].tolist(),
                              format_func=lambda i: f"{i} - {names[i]}"))
    row = df[df["id"] == sub_id].iloc[0]

    # Widgets use the id in their key, so they refill when another row is selected.
    e_name = st.text_input("Name", value=row["name"], key=f"name_{sub_id}")
    c1, c2 = st.columns(2)
    e_category = c1.selectbox("Category", CATEGORIES,
                              index=CATEGORIES.index(row["category"]), key=f"cat_{sub_id}")
    e_amount = c2.number_input("Amount (₹)", min_value=0.0, value=float(row["amount"]),
                               step=10.0, format="%.2f", key=f"amt_{sub_id}")
    e_billing = st.radio("Billing cycle", CYCLES, index=CYCLES.index(row["billing_cycle"]),
                         horizontal=True, key=f"bill_{sub_id}")
    c3, c4 = st.columns(2)
    e_start = c3.date_input("Start date", value=date.fromisoformat(row["start_date"]),
                            min_value=date(2000, 1, 1), max_value=date(2100, 12, 31),
                            key=f"start_{sub_id}")
    e_renewal = c4.date_input("Renewal date", value=date.fromisoformat(row["renewal_date"]),
                              min_value=date(2000, 1, 1), max_value=date(2100, 12, 31),
                              key=f"renew_{sub_id}")
    e_status = st.radio("Status", STATUSES, index=STATUSES.index(row["status"]),
                        horizontal=True, key=f"stat_{sub_id}")

    if st.button("Save changes"):
        if e_name.strip() == "":
            st.error("Service name cannot be empty.")
        elif e_amount <= 0:
            st.error("Amount must be greater than 0.")
        elif e_renewal < e_start:
            st.error("Renewal date cannot be before the start date.")
        else:
            update_subscription(sub_id, e_name.strip(), e_category, float(e_amount),
                                e_billing, e_start, e_renewal, e_status)
            flash("success", f"{e_name.strip()} has been updated.")
            st.rerun()

    # ---- Quick status change
    st.subheader("Status")
    new_status = "Inactive" if row["status"] == "Active" else "Active"
    st.caption(f"Currently {row['status'].lower()}.")
    if st.button(f"Set as {new_status.lower()}"):
        update_status(sub_id, new_status)
        flash("success", f"'{row['name']}' is now {new_status}.")
        st.rerun()

    # ---- Delete (needs confirmation)
    st.subheader("Remove subscription")
    confirm = st.checkbox(f"Confirm removal of {row['name']}",
                          key=f"confirm_{sub_id}")
    if st.button("Remove subscription"):
        if confirm:
            delete_subscription(sub_id)
            flash("success", f"{row['name']} has been removed.")
            st.rerun()
        else:
            st.warning("Confirm removal before continuing.")


# ---------------------------------------------------- 4. EXPENSE ANALYTICS
def show_analytics():
    show_page_header(
        "Spending insights",
        "See how your active subscriptions add up each month.",
    )

    df = load_data()
    active = get_active(df)
    if active.empty:
        st.info("No active subscriptions to analyse yet.")
        return

    monthly_total = total_monthly(df)
    top_row = active.loc[active["monthly_cost"].idxmax()]
    low_row = active.loc[active["monthly_cost"].idxmin()]

    st.subheader("At a glance")
    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Monthly spend", rupees(monthly_total))
    s2.metric("Average per service", rupees(monthly_total / len(active)))
    s3.metric("Highest monthly cost", top_row["name"], rupees(top_row["monthly_cost"]), delta_color="off")
    s4.metric("Lowest monthly cost", low_row["name"], rupees(low_row["monthly_cost"]), delta_color="off")

    by_category = active.groupby("category")["monthly_cost"].sum().sort_values(ascending=False)

    left, right = st.columns(2)

    # ---- Chart 1: Pie chart
    with left:
        st.subheader("Spend by category")
        fig1, ax1 = plt.subplots(figsize=(5, 5))
        ax1.pie(by_category.values, labels=by_category.index, autopct="%1.1f%%",
                startangle=90, colors=CHART_COLORS[:len(by_category)])
        ax1.axis("equal")
        st.pyplot(fig1)
        plt.close(fig1)

    # ---- Chart 2: Bar chart
    with right:
        st.subheader("Monthly cost by subscription")
        ordered = active.sort_values("monthly_cost", ascending=False)
        fig2, ax2 = plt.subplots(figsize=(5, 5))
        ax2.bar(ordered["name"], ordered["monthly_cost"], color="#6C63FF")
        ax2.set_ylabel("Monthly cost (₹)")
        ax2.set_xlabel("Subscription")
        plt.setp(ax2.get_xticklabels(), rotation=45, ha="right")
        ax2.spines["top"].set_visible(False)
        ax2.spines["right"].set_visible(False)
        fig2.tight_layout()
        st.pyplot(fig2)
        plt.close(fig2)

    # ---- Category summary table
    st.subheader("Category details")
    summary = pd.DataFrame({
        "Subscriptions": active.groupby("category")["id"].count(),
        "Monthly spend (₹)": by_category.round(2),
    }).sort_values("Monthly spend (₹)", ascending=False)
    summary["Share (%)"] = (summary["Monthly spend (₹)"] / monthly_total * 100).round(1)
    st.table(summary)

    st.write(f"Your highest-spend category is **{by_category.index[0]}** "
             f"at **{by_category.iloc[0] / monthly_total * 100:.1f}%** of monthly spend.")


# --------------------------------------------------- 5. UPCOMING RENEWALS
def highlight_soon(row):
    """Colour a row red if it renews within 7 days."""
    if row["Days Left"] <= 7:
        return ["background-color: #FEE2E2; color: #991B1B"] * len(row)
    return [""] * len(row)


def show_renewals():
    show_page_header(
        "Renewal calendar",
        "See upcoming charges and dates that need attention.",
    )

    df = load_data()
    active = get_active(df)
    if active.empty:
        st.info("No active subscriptions yet.")
        return

    window = st.slider("Show the next", min_value=7,
                       max_value=90, value=30, step=1, format="%d days")

    upcoming = active[(active["days_left"] >= 0) & (active["days_left"] <= window)]
    upcoming = upcoming.sort_values("days_left")
    overdue = active[active["days_left"] < 0].sort_values("days_left")

    st.subheader(f"Next {window} days")
    if upcoming.empty:
        st.info(f"No renewals in the next {window} days.")
    else:
        soon = upcoming[upcoming["days_left"] <= 7]
        if len(soon) > 0:
            st.warning(f"{len(soon)} subscription(s) renew within the next 7 days.")

        table = upcoming[["name", "renewal_date", "days_left", "amount", "billing_cycle"]].copy()
        table.columns = ["Name", "Renewal Date", "Days Left", "Amount (₹)", "Billing"]
        st.dataframe(table.style.apply(highlight_soon, axis=1), hide_index=True)

    if not overdue.empty:
        st.subheader("Past renewal dates")
        st.error("These active subscriptions have a past renewal date. Update them in Subscriptions.")
        old = overdue[["name", "renewal_date", "days_left"]].copy()
        old.columns = ["Name", "Renewal Date", "Days Left"]
        st.dataframe(old, hide_index=True)


# ---------------------------------------------------------------- SIDEBAR
st.sidebar.title("SubTrack")
st.sidebar.caption("SUBSCRIPTION MANAGER")
page = st.sidebar.radio(
    "Workspace",
    PAGE_OPTIONS,
    key="navigation",
)
st.sidebar.divider()
st.sidebar.markdown("Your recurring costs, organized.")

show_flash()  # shows "saved / updated / deleted" messages after a reload

if page == "Overview":
    show_dashboard()
elif page == "Add subscription":
    show_add_subscription()
elif page == "Subscriptions":
    show_manage_subscriptions()
elif page == "Spending insights":
    show_analytics()
else:
    show_renewals()
