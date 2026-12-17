"""Week 10 | Filters and interactivity.

Adapted from Dr. Dina Deifallah's lecture10_app.py (MIT, see LICENSE).
https://github.com/dina-deifallah/data-viz-class-material-w2026/tree/main/week10
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="CO₂ emissions explorer", layout="wide")


@st.cache_data
def load_data():
    # The data and week10 folders sit next to each other.
    path = Path(__file__).resolve().parent.parent / "data" / "co2_emissions.csv"
    return pd.read_csv(path)


df = load_data()
st.title("CO₂ emissions explorer")

# A region changes the list of countries you can choose.
with st.sidebar:
    st.header("Filters")
    regions = ["All regions"] + sorted(df["Region"].unique())
    selected_region = st.selectbox("Region", regions)

    if selected_region == "All regions":
        country_options = sorted(df["Country"].unique())
    else:
        country_options = sorted(df.loc[df["Region"] == selected_region, "Country"].unique())

    selected_countries = st.multiselect("Countries", country_options, default=country_options[:3])
    year_range = st.slider(
        "Year range",
        min_value=int(df["Year"].min()),
        max_value=int(df["Year"].max()),
        value=(2000, 2022),
    )
    st.divider()
    metric = st.radio("Chart metric", ["Total CO₂ (Mt)", "CO₂ per capita"])

if not selected_countries:
    st.info("Select at least one country in the sidebar to see the results.")
    st.stop()

# Keep only the rows that match the selected countries and years.
first_year, last_year = year_range
filtered = df[
    df["Country"].isin(selected_countries)
    & df["Year"].between(first_year, last_year)
]

# Exercise 10 starts here. The three cards always describe total emissions.
# 1. Pick the first and last years and add up each year's emissions.
first = filtered[filtered["Year"] == first_year]
latest = filtered[filtered["Year"] == last_year]
first_total = first["CO2_Mt"].sum()
last_total = latest["CO2_Mt"].sum()

# 2. Compare the totals. The percentage format turns 0.164 into 16.4%.
if first_total == 0:
    change_text = "N/A"
else:
    change = (last_total - first_total) / first_total
    change_text = f"{change:+.1%}" if change != 0 else "0.0%"

# 3. Find the row with the largest amount in the last year and read its country.
top_row = latest["CO2_Mt"].idxmax()
top_country = latest.loc[top_row, "Country"]

# Show the three answers above the charts.
st.caption("The cards show total emissions for the selected countries. Mt means million tonnes.")
total_card, change_card, leader_card = st.columns(3)
total_card.metric(f"Total CO₂ in {last_year}", f"{last_total:,.1f} Mt", border=True)
change_card.metric(f"Change from {first_year} to {last_year}", change_text, border=True)
leader_card.metric(f"Highest emissions in {last_year}", top_country, border=True)
# Exercise 10 ends here.

# The sidebar switch changes the units on both charts.
if metric == "Total CO₂ (Mt)":
    y_col = "CO2_Mt"
    y_label = "CO₂ (Mt)"
else:
    y_col = "CO2_per_capita"
    y_label = "CO₂ per person (tonnes)"

chart_height = max(350, 110 + 27 * len(selected_countries))
col1, col2 = st.columns([1.2, 1])

with col1:
    st.subheader("Emissions over time")
    fig1 = px.line(
        filtered.sort_values("Year"),
        x="Year", y=y_col, color="Country",
        labels={y_col: y_label},
        color_discrete_sequence=["#166992", "#BC531A", "#007968"] + px.colors.qualitative.Dark24,
        markers=(first_year == last_year),
    )
    fig1.update_layout(
        height=chart_height,
        margin=dict(t=15, b=10, l=0, r=10),
        legend=dict(title=None, orientation="h", y=-0.14),
    )
    # Keep both ends of the selected range on the axis.
    years = list(range(first_year, last_year + 1))
    if len(years) > 6:
        years = [round(first_year + i * (last_year - first_year) / 5) for i in range(6)]
    fig1.update_xaxes(title=None, tickvals=years, tickformat="d")
    fig1.update_traces(line_width=2.8)
    st.plotly_chart(fig1, width="stretch")

with col2:
    st.subheader(f"Country ranking in {last_year}")
    ranking = latest.sort_values(y_col)
    fig2 = px.bar(
        ranking, x=y_col, y="Country", orientation="h",
        labels={y_col: y_label},
        color_discrete_sequence=["#25679B"],
        text_auto=",.1f" if y_col == "CO2_Mt" else ".2f",
    )
    fig2.update_layout(height=chart_height, margin=dict(t=15, b=10, l=0, r=10), bargap=0.36)
    fig2.update_xaxes(range=[0, ranking[y_col].max() * 1.32])
    fig2.update_yaxes(title=None)
    fig2.update_traces(textposition="outside", cliponaxis=False, marker_line_width=0)
    st.plotly_chart(fig2, width="stretch")

st.caption(
    "Source · [Week 10 course data]"
    "(https://github.com/dina-deifallah/data-viz-class-material-w2026/blob/main/data/co2_emissions.csv)"
    " · [Our World in Data](https://ourworldindata.org/co2-emissions)"
)
