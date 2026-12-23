import os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="U.S. Hospital Bed Capacity & Shortage Risk",
    page_icon="🏥",
    layout="wide",
)

MART_DIR = os.path.join("data", "marts")


@st.cache_data
def load_data():
    dim_region = pd.read_csv(os.path.join(MART_DIR, "dim_region.csv"))
    fact = pd.read_csv(os.path.join(MART_DIR, "fact_capacity_projections.csv"))
    mart_critical = pd.read_csv(os.path.join(MART_DIR, "mart_critical_bed_shortage.csv"))
    return dim_region, fact, mart_critical


dim_region, fact, mart_critical = load_data()

# Başlık
st.title("U.S. Hospital Bed Capacity & Shortage Risk")
st.caption("6 / 12 / 18-Month General & ICU Projections Across 305 U.S. HRRs")

# Üst Filtreler (Single select — çift sayımı önler)
f1, f2, f3 = st.columns([1, 1, 2])
with f1:
    horizon = st.selectbox("Horizon Months", options=[6, 12, 18], index=0)
with f2:
    bed_type = st.selectbox("Bed Type", options=["ICU", "General"], index=0)

filtered_fact = fact[
    (fact["horizon_months"] == horizon) & (fact["bed_type"] == bed_type)
].copy()

filtered_critical = mart_critical[
    (mart_critical["horizon_months"] == horizon) & (mart_critical["bed_type"] == bed_type)
].copy()

risk_order = ["Severe Deficit", "Critical", "High Risk", "Manageable"]
risk_colors = {
    "Severe Deficit": "#7B1FA2",
    "Critical": "#1E88E5",
    "High Risk": "#0D47A1",
    "Manageable": "#EF6C00",
}

tab1, tab2 = st.tabs(["Executive Capacity Overview", "Critical Bed Shortage Drilldown"])

# --- SAYFA 1: EXECUTIVE CAPACITY OVERVIEW ---
with tab1:
    total_avail = int(filtered_fact["available_beds"].sum())
    total_needed = int(filtered_fact["beds_needed"].sum())
    net_balance = total_avail - total_needed
    critical_hrrs = int(
        filtered_fact[
            filtered_fact["capacity_risk_level"].isin(["Critical", "Severe Deficit"])
        ]["hrr_name"].nunique()
    )

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Available Beds", f"{total_avail:,}")
    k2.metric("Total Beds Needed", f"{total_needed:,}")
    k3.metric("Net Bed Surplus / Deficit", f"{net_balance:,}")
    k4.metric("Critical HRRs", f"{critical_hrrs}")

    c_left, c_right = st.columns([1.4, 1])

    with c_left:
        state_agg = (
            filtered_fact.groupby("state_code", as_index=False)[
                ["available_beds", "beds_needed"]
            ]
            .sum()
            .sort_values("beds_needed", ascending=False)
            .head(10)
            .sort_values("beds_needed", ascending=True)
        )
        state_long = state_agg.melt(
            id_vars="state_code",
            value_vars=["available_beds", "beds_needed"],
            var_name="Metric",
            value_name="Beds",
        )
        state_long["Metric"] = state_long["Metric"].map(
            {
                "available_beds": "Total Available Beds",
                "beds_needed": "Total Beds Needed",
            }
        )
        fig_bar = px.bar(
            state_long,
            x="Beds",
            y="state_code",
            color="Metric",
            barmode="group",
            orientation="h",
            title="Top 10 States: Available vs. Needed Beds",
            labels={"state_code": "State", "Beds": "Beds"},
            color_discrete_map={
                "Total Available Beds": "#1E88E5",
                "Total Beds Needed": "#0D47A1",
            },
        )
        fig_bar.update_layout(legend_title_text="", legend=dict(orientation="h", y=-0.18))
        st.plotly_chart(fig_bar, use_container_width=True)

    with c_right:
        risk_counts = (
            filtered_fact.groupby("capacity_risk_level", as_index=False)["hrr_name"]
            .nunique()
            .rename(columns={"hrr_name": "HRR Count"})
        )
        fig_donut = px.pie(
            risk_counts,
            names="capacity_risk_level",
            values="HRR Count",
            hole=0.55,
            title=f"HRRs by Risk Level ({horizon}M {bed_type})",
            category_orders={"capacity_risk_level": risk_order},
            color="capacity_risk_level",
            color_discrete_map=risk_colors,
        )
        fig_donut.add_annotation(
            text=f"<b>{filtered_fact['hrr_name'].nunique()}</b>",
            showarrow=False,
            font_size=22,
        )
        fig_donut.update_traces(textinfo="value+percent")
        st.plotly_chart(fig_donut, use_container_width=True)

# --- SAYFA 2: CRITICAL BED SHORTAGE DRILLDOWN ---
with tab2:
    d_left, d_right = st.columns([1.2, 1])

    with d_left:
        st.subheader("Top Deficit Regions")
        display_df = filtered_critical[
            [
                "hrr_name",
                "state_code",
                "available_beds",
                "beds_needed",
                "beds_short",
                "pct_available_needed",
                "capacity_risk_level",
            ]
        ].rename(
            columns={
                "hrr_name": "Region",
                "state_code": "State",
                "available_beds": "Available Beds",
                "beds_needed": "Beds Needed",
                "beds_short": "Bed Shortage",
                "pct_available_needed": "% of Available Beds Needed",
                "capacity_risk_level": "Risk Level",
            }
        )
        st.dataframe(display_df, use_container_width=True, hide_index=True, height=480)

    with d_right:
        scatter_df = filtered_fact.merge(
            dim_region[["hrr_name", "pct_population_65_plus"]],
            on="hrr_name",
            how="left",
        )
        fig_scatter = px.scatter(
            scatter_df,
            x="pct_population_65_plus",
            y="pct_available_needed",
            color="capacity_risk_level",
            hover_name="hrr_name",
            title="65+ Population Share vs. Capacity Pressure",
            labels={
                "pct_population_65_plus": "65+ Population Share (%)",
                "pct_available_needed": "% of Available Beds Needed",
                "capacity_risk_level": "Risk Level",
            },
            category_orders={"capacity_risk_level": risk_order},
            color_discrete_map=risk_colors,
        )
        fig_scatter.update_layout(legend_title_text="", legend=dict(orientation="h", y=-0.2))
        st.plotly_chart(fig_scatter, use_container_width=True)