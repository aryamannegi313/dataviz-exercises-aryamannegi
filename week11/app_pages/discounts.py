"""Week 11, task 2. Compare discounted and full-price order lines."""

import streamlit as st
from utils import kpis, load_data

df = load_data()
period = f"{df['order_year'].min()}–{df['order_year'].max()}"
st.title("How do discounts affect profit?")
st.caption(f"All Superstore order lines, {period}. An order can contain several product lines.")

# Split the rows into two groups. Each group uses the same profit margin formula.
discounted = kpis(df[df["discount"] > 0])
full_price = kpis(df[df["discount"] == 0])

# 1. Compare sales dollars, since different order lines can have different values.
share = discounted["sales"] / df["sales"].sum()

# 2. Subtract the margins before rounding. Multiply by 100 for percentage points.
gap = (discounted["margin"] - full_price["margin"]) * 100

# 3. Count every row with a loss. One order can have several such rows.
loss_lines = (df["profit"] < 0).sum()

left, middle, right = st.columns(3)
left.metric(
    "Share of sales at a discount", f"{share:.1%}",
    help="Sales on lines with a discount divided by total sales.",
    border=True, height="stretch",
)
middle.metric(
    "Margin on discounted sales", f"{discounted['margin']:.1%}",
    delta=f"{gap:+.1f} pts vs full price",
    delta_color="orange" if gap < 0 else "blue",
    help=(f"Full-price margin was {full_price['margin']:.1%}. "
          "The difference is measured in percentage points."),
    border=True, height="stretch",
)
right.metric(
    "Loss-making order lines", f"{loss_lines:,}",
    help=f"Lines with profit below zero, out of {len(df):,} order lines.",
    border=True, height="stretch",
)
