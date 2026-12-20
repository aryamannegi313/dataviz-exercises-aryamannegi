"""Load Superstore once and calculate profit margin consistently across pages."""

import json
from pathlib import Path

import pandas as pd
import streamlit as st

# The map uses two-letter codes. The CSV contains full names.
STATE_CODES = {
    'Alabama': 'AL', 'Alaska': 'AK', 'Arizona': 'AZ', 'Arkansas': 'AR', 'California': 'CA',
    'Colorado': 'CO', 'Connecticut': 'CT', 'Delaware': 'DE',
    'District of Columbia': 'DC', 'Florida': 'FL', 'Georgia': 'GA', 'Hawaii': 'HI', 'Idaho': 'ID',
    'Illinois': 'IL', 'Indiana': 'IN', 'Iowa': 'IA', 'Kansas': 'KS',
    'Kentucky': 'KY', 'Louisiana': 'LA', 'Maine': 'ME', 'Maryland': 'MD',
    'Massachusetts': 'MA', 'Michigan': 'MI', 'Minnesota': 'MN',
    'Mississippi': 'MS', 'Missouri': 'MO', 'Montana': 'MT', 'Nebraska': 'NE',
    'Nevada': 'NV', 'New Hampshire': 'NH', 'New Jersey': 'NJ',
    'New Mexico': 'NM', 'New York': 'NY', 'North Carolina': 'NC',
    'North Dakota': 'ND', 'Ohio': 'OH', 'Oklahoma': 'OK', 'Oregon': 'OR',
    'Pennsylvania': 'PA', 'Rhode Island': 'RI', 'South Carolina': 'SC',
    'South Dakota': 'SD', 'Tennessee': 'TN', 'Texas': 'TX', 'Utah': 'UT',
    'Vermont': 'VT', 'Virginia': 'VA', 'Washington': 'WA',
    'West Virginia': 'WV', 'Wisconsin': 'WI', 'Wyoming': 'WY',
}


@st.cache_data
def state_boundaries():
    """Read the local US outlines so the map also works without a map server."""
    path = Path(__file__).resolve().parent / 'data' / 'states.geojson'
    return json.loads(path.read_text(encoding="utf-8"))


@st.cache_data
def load_data():
    # Keep the data in the exercise folder so it runs from any working directory.
    path = Path(__file__).resolve().parent / 'data' / 'superstore.csv'
    df = pd.read_csv(
        path, encoding='cp1252', parse_dates=['Order Date', 'Ship Date'],
        date_format='%m/%d/%Y', dtype={'Postal Code': str},
    )
    df.columns = df.columns.str.lower().str.replace(r'[ -]', '_', regex=True)
    return df.assign(
        postal_code=df['postal_code'].str.zfill(5),
        order_year=df['order_date'].dt.year,
        order_month=df['order_date'].dt.to_period('M').dt.to_timestamp(),
        state_code=df['state'].map(STATE_CODES),
    )


def profit_margin(profit, sales):
    """Use totals for each group so a large sale has the right weight."""
    return profit / sales


def kpis(df):
    sales, profit = df['sales'].sum(), df['profit'].sum()
    return {'sales': sales, 'profit': profit, 'margin': profit_margin(profit, sales),
            'orders': df['order_id'].nunique()}


def margin_by(df, columns):
    """Add up profit and sales first, then calculate each group's margin."""
    totals = df.groupby(columns, as_index=False)[['profit', 'sales']].sum()
    totals['margin'] = profit_margin(totals['profit'], totals['sales'])
    return totals
