"""Monitor the business over time, by location and by customer segment."""

import calendar
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from utils import kpis, load_data, margin_by, profit_margin, state_boundaries

df = load_data()
latest = df['order_year'].max()
this_year = df[df['order_year'] == latest]
last_year = df[df['order_year'] == latest - 1]
now, before = kpis(this_year), kpis(last_year)

st.title('How is the business performing?')
st.caption(f'Superstore orders, {latest} compared with {latest - 1}. '
           f'The small charts in the cards show {latest} month by month.')

# Compare the latest year with the previous one.

monthly = this_year.groupby('order_month').agg(
    sales=('sales', 'sum'), profit=('profit', 'sum'), orders=('order_id', 'nunique'))
monthly['margin'] = profit_margin(monthly['profit'], monthly['sales'])

growth = {k: now[k] / before[k] - 1 for k in ['sales', 'profit', 'orders']}
margin_change = (now['margin'] - before['margin']) * 100        # percentage points


def tone(change):
    # The same blue and orange indicate the direction of change throughout the app.
    return 'blue' if change >= 0 else 'orange'


c1, c2, c3, c4 = st.columns(4)
c1.metric('Sales', f"${now['sales']:,.0f}", f"{growth['sales']:+.1%} vs {latest - 1}",
          delta_color=tone(growth['sales']), border=True,
          chart_data=monthly['sales'], chart_type='area')
c2.metric('Profit', f"${now['profit']:,.0f}", f"{growth['profit']:+.1%} vs {latest - 1}",
          delta_color=tone(growth['profit']), border=True,
          chart_data=monthly['profit'], chart_type='area')
c3.metric('Profit margin', f"{now['margin']:.1%}", f"{margin_change:+.1f} pts vs {latest - 1}",
          delta_color=tone(margin_change), border=True,
          chart_data=monthly['margin'], chart_type='area')
c4.metric('Orders', f"{now['orders']:,}", f"{growth['orders']:+.1%} vs {latest - 1}",
          delta_color=tone(growth['orders']), border=True,
          chart_data=monthly['orders'], chart_type='bar')


# Each tab looks at the same business from a different angle.

tab_time, tab_where, tab_who = st.tabs(['Over time', 'Where', 'Who'])

with tab_time:
    by_month = (df.assign(month=df['order_date'].dt.month)
                  .groupby(['order_year', 'month'], as_index=False)['sales'].sum())
    # highlight column drives the colours declaratively (no per-trace loop)
    by_month['highlight'] = by_month['order_year'].eq(latest).map(
        {True: str(latest), False: 'Earlier years'})

    # latest year blue, earlier years grey context
    fig = px.line(by_month, x='month', y='sales', color='highlight',
                  line_group='order_year',            # one line per year, two colours
                  color_discrete_map={str(latest): '#2E75B6', 'Earlier years': '#AAAAAA'},
                  category_orders={'highlight': ['Earlier years', str(latest)]},  # latest on top
                  custom_data=['order_year'],
                  title=f"Monthly sales, {df['order_year'].min()}-{latest}",
                  template='plotly_white')
    fig.update_traces(line_width=1.5,
                      hovertemplate='%{customdata[0]}, month %{x}: %{y:$,.0f}<extra></extra>')
    fig.update_traces(line_width=3, selector={'name': str(latest)})  # thicker focus line
    fig.update_layout(showlegend=False, margin=dict(r=120, t=70, l=0, b=35))
    fig.update_xaxes(title=None, showgrid=False, tickvals=list(range(1, 13)),
                     ticktext=list(calendar.month_abbr)[1:])
    fig.update_yaxes(title=None, tickformat='$,.0f', rangemode='tozero')

    dec = by_month[by_month['month'] == 12].set_index('order_year')['sales']
    fig.add_annotation(x=12, y=dec[latest], text=str(latest), showarrow=False,
                       xanchor='left', xshift=8, font={'color': '#2E75B6', 'size': 13})
    fig.add_annotation(x=12, y=dec.drop(latest).max(), text='Earlier years', showarrow=False,
                       xanchor='left', xshift=8, font={'color': 'slategrey'})
    st.plotly_chart(fig, width='stretch')

# Week 11, task 1. Use the same latest year as the Overview cards.
with tab_where:
    states = margin_by(this_year, ['state', 'state_code'])
    regions = margin_by(this_year, ['region']).sort_values('margin')
    orange, blue = '#E07B39', '#2E75B6'
    left, right = st.columns([1.55, 1], gap='medium')

    with left:
        # White marks break-even. The same distance from zero gives the same intensity.
        boundaries = state_boundaries()
        state_map = px.choropleth(
            states, locations='state_code', geojson=boundaries, projection='albers usa',
            color='margin', color_continuous_scale=[orange, 'white', blue],
            color_continuous_midpoint=0,
            custom_data=['state', 'profit', 'sales'],
            title=f'Profit margin by state, {latest}',
        )
        state_map.update_traces(
            marker_line_color='#8593A0', marker_line_width=0.6,
            hovertemplate=('<b>%{customdata[0]}</b><br>Margin %{z:.1%}'
                           '<br>Profit %{customdata[1]:$,.0f}'
                           '<br>Sales %{customdata[2]:$,.0f}<extra></extra>'),
        )
        # Grey marks states where there are no sales to measure.
        present = set(states['state_code'])
        missing = [f for f in boundaries['features'] if f['id'] not in present]
        if missing:
            state_map.add_trace(go.Choropleth(
                geojson=dict(type='FeatureCollection', features=missing),
                locations=[f['id'] for f in missing], z=[0] * len(missing),
                colorscale=['#DDE1E6', '#DDE1E6'], showscale=False,
                marker_line_color='#8593A0', marker_line_width=0.6,
                hovertemplate='%{location} · No orders<extra></extra>',
            ))
        # A small dot makes Washington, DC easier to find and hover over.
        dc = states[states['state_code'] == 'DC']
        if not dc.empty:
            state_map.add_trace(go.Scattergeo(
                lon=[-77.02], lat=[38.90], mode='markers', showlegend=False,
                marker=dict(size=8, color=dc['margin'], coloraxis='coloraxis',
                            line=dict(width=1, color='white')),
                text=['District of Columbia'], customdata=dc[['margin', 'profit', 'sales']],
                hovertemplate=('<b>%{text}</b><br>Margin %{customdata[0]:.1%}'
                               '<br>Profit %{customdata[1]:$,.0f}'
                               '<br>Sales %{customdata[2]:$,.0f}<extra></extra>'),
            ))
            # Putting the coordinate layer first lets Plotly use just the local outlines.
            state_map.data = (state_map.data[-1], *state_map.data[:-1])
        state_map.update_geos(visible=False, bgcolor='rgba(0,0,0,0)')
        state_map.update_layout(
            height=390, title_x=0, margin=dict(t=55, b=10, l=0, r=0),
            coloraxis_colorbar=dict(
                orientation='h', x=0.5, xanchor='center', y=0, yanchor='top',
                len=0.85, thickness=10, tickformat='.0%', title=None, outlinewidth=0,
            ),
        )
        st.plotly_chart(state_map, width='stretch')
        st.caption('Orange shows a loss, white shows break-even and blue shows a profit. '
                   'Grey means there were no order lines for that state.')

    with right:
        # Plotly places the last category at the top of a horizontal bar chart.
        bars = px.bar(
            regions, x='margin', y='region', orientation='h',
            title=f'Profit margin by region, {latest}',
            custom_data=['profit', 'sales'],
        )
        bars.update_traces(
            marker_color=[blue if m >= 0 else orange for m in regions['margin']],
            marker_line_width=0, texttemplate='%{x:.1%}', textposition='outside',
            cliponaxis=False,
            hovertemplate=('<b>%{y}</b><br>Margin %{x:.1%}'
                           '<br>Profit %{customdata[0]:$,.0f}'
                           '<br>Sales %{customdata[1]:$,.0f}<extra></extra>'),
        )
        bars.update_layout(
            height=390, title_x=0, bargap=0.4,
            margin=dict(t=55, b=45, l=0, r=10),
        )
        bars.update_xaxes(
            title=None, tickformat='.0%', nticks=5, zeroline=True, zerolinecolor='#8593A0',
            range=[min(0, regions['margin'].min() * 1.35),
                   max(0, regions['margin'].max() * 1.35)],
        )
        bars.update_yaxes(title=None, showgrid=False)
        st.plotly_chart(bars, width='stretch')
        st.caption('Profit margin equals total profit divided by total sales in each region.')

with tab_who:
    seg = (df[df['order_year'] >= latest - 1]
             .groupby(['segment', 'order_year'], as_index=False)[['sales', 'profit']].sum()
             .assign(margin=lambda d: profit_margin(d['profit'], d['sales']),
                     year=lambda d: d['order_year'].astype(str)))
    order = (seg[seg['order_year'] == latest]
                .sort_values('sales', ascending=False)['segment'].tolist())  # biggest first

    # latest year blue, previous grey
    fig = px.bar(seg, x='margin', y='segment', color='year', orientation='h',
                 barmode='group',
                 color_discrete_map={str(latest): '#2E75B6', str(latest - 1): '#AAAAAA'},
                 category_orders={'segment': order, 'year': [str(latest), str(latest - 1)]},
                 hover_data={'sales': ':$,.0f', 'year': True, 'margin': ':.1%'},
                 labels={'margin': 'Profit margin', 'segment': '', 'year': 'Year',
                         'sales': 'Sales'},
                 title=f'Profit margin by customer segment, {latest - 1} and {latest}',
                 template='plotly_white')
    fig.update_traces(texttemplate='%{x:.1%}', textposition='outside', cliponaxis=False,
                      marker_line_width=0)
    fig.update_layout(height=500, title_x=0, bargap=0.35, bargroupgap=0.05,
                      legend={'title': None, 'orientation': 'h', 'x': 0, 'y': 1.1,
                              'traceorder': 'reversed'})
    fig.update_xaxes(visible=False, range=[0, seg['margin'].max() * 1.25])
    fig.update_yaxes(showgrid=False)
    st.plotly_chart(fig, width='stretch')
