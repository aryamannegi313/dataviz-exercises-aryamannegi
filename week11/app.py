"""Week 11 | Superstore
Adapted from Dr. Dina Deifallah's Week 11 starter app under the MIT license.
https://github.com/dina-deifallah/data-viz-class-material-w2026/tree/main/week11
"""

import streamlit as st

st.set_page_config(
    page_title="Superstore performance", page_icon=":material/storefront:", layout="wide"
)

# The Overview is the home page. Diagnose contains two more detailed questions.
page = st.navigation(
    {
        "Monitor": [
            st.Page("app_pages/overview.py", title="How is the business performing?",
                    icon=":material/monitoring:", default=True),
        ],
        "Diagnose": [
            st.Page("app_pages/products.py", title="Which products make and lose money?",
                    icon=":material/category:"),
            st.Page("app_pages/discounts.py", title="How do discounts affect profit?",
                    icon=":material/sell:"),
        ],
    },
    position="top",
)
page.run()
