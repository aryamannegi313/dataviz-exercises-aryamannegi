# Week 11 | Superstore performance

This Streamlit dashboard explores sales and profit across Superstore's 9,994 order lines from 2014 to 2017.

## Explore the dashboard

- **Monitor → How is the business performing?** Compare annual results. Open **Where** between **Over time** and **Who** to see a state map and regional ranking for the latest year.
- **Diagnose → Which products make and lose money?** Compare subcategories and the category-by-region heatmap.
- **Diagnose → How do discounts affect profit?** See the discounted share of sales, the margin on those sales and the number of loss-making order lines. The three cards cover all four years.

## How to read the results

The map shows profit margin, calculated as total profit divided by total sales for each place. White marks zero, blue means profit, orange means loss and grey means no orders. All four regions have a positive margin in 2017, although some states made a loss.

The discount comparison uses sales dollars. A line qualifies for the discounted group when its discount is above zero. The change shown under the discounted margin is its difference from the full-price margin in percentage points. A loss-making line has negative profit. The comparison describes an association and cannot establish how the same sale would have performed at another price.

## Run locally

From the repository folder containing `week11`, use Python 3.12 and run these two commands.

```bash
python -m pip install -r week11/requirements.txt
python -m streamlit run week11/app.py
```

The app reads the CSV and map outlines from `week11/data`. The Streamlit Community Cloud entry point is `week11/app.py`.

## Credits

- Adapted from [Dr. Dina Deifallah’s Week 11 starter app](https://github.com/dina-deifallah/data-viz-class-material-w2026/tree/main/week11) and [class exercise](https://github.com/dina-deifallah/data-viz-class-material-w2026/blob/main/week11/lecture11_notes.ipynb). The original MIT license is included.
- [Superstore CSV used in the course](https://github.com/dina-deifallah/data-viz-class-material-w2026/blob/main/data/superstore.csv) from the [Superstore dataset](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final).
- State outlines converted to GeoJSON from [Plotly’s US boundaries](https://cdn.plot.ly/usa_110m.json), based on [Natural Earth](https://www.naturalearthdata.com/).
