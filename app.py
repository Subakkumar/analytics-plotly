import dash
from dash import dcc, html, Input, Output, dash_table
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import pandas as pd
import numpy as np

# ── Load Data ──────────────────────────────────────────
df = pd.read_csv('data/orders.csv', parse_dates=['order_date'])
df['month']       = df['order_date'].dt.to_period('M').astype(str)
df['month_num']   = df['order_date'].dt.month
df['year']        = df['order_date'].dt.year
df['day_of_week'] = df['order_date'].dt.day_name()
df['hour']        = df['order_date'].dt.hour
df_c = df[df['status'] == 'completed'].copy()

# ── Colors ─────────────────────────────────────────────
C = {
    'bg':    '#07080f', 'panel': '#0d1018', 'panel2': '#111520',
    'blue':  '#4fc3f7', 'cyan':  '#00e5ff', 'green':  '#00e676',
    'orange':'#ff6b35', 'red':   '#ff4444', 'gold':   '#ffd740',
    'purple':'#7c4dff', 'text':  '#e8f4f8', 'muted':  '#6b8fa3',
    'line':  '#1e2d3d',
    'chart': ['#4fc3f7','#00e676','#ff6b35','#7c4dff',
              '#ffd740','#00e5ff','#ff4081','#69f0ae']
}

app = dash.Dash(__name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    title='Analytics Dashboard')

# ── Helpers ────────────────────────────────────────────
def cl(height=300, title=''):
    return dict(
        title=dict(text=title,
                   font=dict(color=C['muted'], size=11,
                             family='Share Tech Mono'),
                   x=0, pad=dict(b=10)),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color=C['text'], family='Rajdhani'),
        height=height,
        margin=dict(l=10, r=10, t=40, b=10),
        xaxis=dict(gridcolor=C['line'], showline=False,
                   tickfont=dict(size=10, color=C['muted'])),
        yaxis=dict(gridcolor=C['line'], showline=False,
                   tickfont=dict(size=10, color=C['muted'])),
        legend=dict(bgcolor='rgba(0,0,0,0)', font=dict(size=10)),
        hoverlabel=dict(bgcolor=C['panel2'], bordercolor=C['blue'],
                        font=dict(color=C['text']))
    )

def bordered(color=None, flex='1'):
    return {
        'background': C['panel'],
        'border': f'1px solid {color or C["line"]}',
        'borderRadius': '4px', 'padding': '1.25rem',
        'position': 'relative', 'overflow': 'hidden',
        'flex': flex
    }

def kpi(title, val, sub='', color=None):
    return html.Div([
        html.Div(style={
            'position': 'absolute', 'top': 0, 'left': 0, 'right': 0,
            'height': '2px',
            'background': f'linear-gradient(90deg,{color or C["blue"]},transparent)'
        }),
        html.Div(title, style={
            'fontFamily': 'Share Tech Mono', 'fontSize': '.58rem',
            'letterSpacing': '.2em', 'color': C['muted'],
            'textTransform': 'uppercase', 'marginBottom': '.5rem'
        }),
        html.Div(val, style={
            'fontFamily': 'Rajdhani', 'fontWeight': '700',
            'fontSize': '2rem', 'color': color or C['cyan'],
            'lineHeight': '1', 'marginBottom': '.25rem'
        }),
        html.Div(sub, style={
            'fontFamily': 'Share Tech Mono', 'fontSize': '.58rem',
            'color': C['muted']
        })
    ], style={
        'background': C['panel'],
        'border': f'1px solid {color or C["line"]}',
        'borderRadius': '4px', 'padding': '1.25rem',
        'position': 'relative', 'overflow': 'hidden',
        'minHeight': '110px', 'display': 'flex',
        'flexDirection': 'column', 'justifyContent': 'center'
    })

def lbl(txt):
    return html.Div(txt, style={
        'fontFamily': 'Share Tech Mono', 'fontSize': '.58rem',
        'letterSpacing': '.2em', 'color': C['muted'],
        'textTransform': 'uppercase', 'marginBottom': '.4rem'
    })

def dd(id_, options, value, placeholder='All'):
    return dcc.Dropdown(
        id=id_,
        options=[{'label': placeholder, 'value': 'all'}] +
                [{'label': str(o), 'value': str(o)} for o in sorted(options)],
        value=value, clearable=False)

# ── Layout ─────────────────────────────────────────────
app.layout = html.Div([
    html.Link(rel='stylesheet',
              href='https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Rajdhani:wght@300;400;600;700&display=swap'),

    # Navbar
    html.Nav([
        html.Div([
            html.Span('◆ ', style={'color': C['blue']}),
            html.Span('ANALYTICS DASHBOARD', style={
                'fontFamily': 'Share Tech Mono', 'fontSize': '.75rem',
                'letterSpacing': '.25em', 'color': C['text']}),
            html.Span(' // BUSINESS INTELLIGENCE', style={
                'fontFamily': 'Share Tech Mono', 'fontSize': '.6rem',
                'color': C['muted'], 'marginLeft': '.75rem'})
        ], style={'display': 'flex', 'alignItems': 'center'}),
        html.Div([
            html.Span(f'RECORDS: {len(df):,}', style={
                'fontFamily': 'Share Tech Mono', 'fontSize': '.6rem',
                'color': C['muted'], 'marginRight': '1.5rem',
                'letterSpacing': '.1em'}),
            html.Span('● LIVE', style={
                'fontFamily': 'Share Tech Mono', 'fontSize': '.6rem',
                'color': C['green'], 'letterSpacing': '.1em'})
        ], style={'display': 'flex', 'alignItems': 'center'})
    ], style={
        'background': C['panel'], 'borderBottom': f'1px solid {C["line"]}',
        'padding': '.875rem 2rem', 'display': 'flex',
        'justifyContent': 'space-between', 'alignItems': 'center',
        'position': 'sticky', 'top': '0', 'zIndex': '100'
    }),

    html.Div([
        # Filters
        html.Div([
            html.Div([lbl('Category'), dd('f-cat', df['category'].unique(), 'all')], style={'flex': '1'}),
            html.Div([lbl('Region'), dd('f-region', df['region'].unique(), 'all')], style={'flex': '1'}),
            html.Div([lbl('Year'), dd('f-year', df['year'].unique(), 'all', 'All Years')], style={'flex': '1'}),
            html.Div([lbl('Status'), dcc.Dropdown(
                id='f-status',
                options=[{'label': 'All', 'value': 'all'},
                         {'label': 'Completed', 'value': 'completed'},
                         {'label': 'Pending', 'value': 'pending'},
                         {'label': 'Cancelled', 'value': 'cancelled'}],
                value='completed', clearable=False)], style={'flex': '1'}),
        ], style={
            'display': 'flex', 'gap': '1rem',
            'background': C['panel'], 'border': f'1px solid {C["line"]}',
            'borderRadius': '4px', 'padding': '1rem',
            'marginBottom': '1.5rem'
        }),

        # KPI Row
        html.Div(id='kpi-row', style={
            'display': 'grid', 'gridTemplateColumns': 'repeat(6, 1fr)',
            'gap': '1rem', 'marginBottom': '1.5rem'
        }),

        # Row 1 — Revenue trend + Order status
        html.Div([
            html.Div([dcc.Graph(id='rev-trend', config={'displayModeBar': False})],
                     style=bordered(C['blue'], '2')),
            html.Div([dcc.Graph(id='order-status', config={'displayModeBar': False})],
                     style=bordered(C['orange'])),
        ], style={'display': 'flex', 'gap': '1rem', 'marginBottom': '1.5rem'}),

        # Row 2 — Category + Region + Day
        html.Div([
            html.Div([dcc.Graph(id='cat-chart', config={'displayModeBar': False})],
                     style=bordered(C['green'])),
            html.Div([dcc.Graph(id='region-chart', config={'displayModeBar': False})],
                     style=bordered(C['purple'])),
            html.Div([dcc.Graph(id='day-chart', config={'displayModeBar': False})],
                     style=bordered(C['gold'])),
        ], style={'display': 'flex', 'gap': '1rem', 'marginBottom': '1.5rem'}),

        # Row 3 — Profit margin + AOV + Revenue scatter
        html.Div([
            html.Div([dcc.Graph(id='margin-chart', config={'displayModeBar': False})],
                     style=bordered(C['cyan'])),
            html.Div([dcc.Graph(id='aov-chart', config={'displayModeBar': False})],
                     style=bordered(C['red'])),
            html.Div([dcc.Graph(id='discount-chart', config={'displayModeBar': False})],
                     style=bordered(C['blue'])),
        ], style={'display': 'flex', 'gap': '1rem', 'marginBottom': '1.5rem'}),

        # Row 4 — Monthly revenue heatmap + Top products
        html.Div([
            html.Div([dcc.Graph(id='monthly-heat', config={'displayModeBar': False})],
                     style=bordered(C['purple'], '1.5')),
            html.Div([dcc.Graph(id='top-products', config={'displayModeBar': False})],
                     style=bordered(C['green'])),
        ], style={'display': 'flex', 'gap': '1rem', 'marginBottom': '1.5rem'}),

        # Recent orders table
        html.Div([
            html.Div('📋 RECENT ORDERS', style={
                'fontFamily': 'Share Tech Mono', 'fontSize': '.65rem',
                'letterSpacing': '.2em', 'color': C['blue'],
                'marginBottom': '1rem'
            }),
            html.Div(id='orders-table')
        ], style={
            'background': C['panel'], 'border': f'1px solid {C["blue"]}',
            'borderRadius': '4px', 'padding': '1.25rem',
            'marginBottom': '1.5rem'
        }),

    ], style={'maxWidth': '1400px', 'margin': '0 auto', 'padding': '1.5rem 2rem'}),

    html.Footer([
        html.Span('◆ ANALYTICS DASHBOARD', style={
            'fontFamily': 'Share Tech Mono', 'fontSize': '.6rem',
            'letterSpacing': '.2em', 'color': C['muted']}),
        html.Span('github.com/Subakkumar', style={
            'fontFamily': 'Share Tech Mono', 'fontSize': '.6rem',
            'color': C['blue'], 'letterSpacing': '.1em'})
    ], style={
        'borderTop': f'1px solid {C["line"]}', 'padding': '1rem 2rem',
        'display': 'flex', 'justifyContent': 'space-between',
        'background': C['panel']
    })
], style={'background': C['bg'], 'minHeight': '100vh',
          'color': C['text'], 'fontFamily': 'Rajdhani'})

app.index_string = '''
<!DOCTYPE html>
<html>
<head>
{%metas%}
<title>{%title%}</title>
{%favicon%}
{%css%}
<style>
* { box-sizing: border-box; }
body { margin: 0; background: #07080f; scrollbar-width: thin; scrollbar-color: #1e2d3d #07080f; }
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: #07080f; }
::-webkit-scrollbar-thumb { background: #1e2d3d; border-radius: 2px; }
.Select-control { background: #0d1018 !important; border: 1px solid #1e2d3d !important; border-radius: 3px !important; }
.Select-value-label { color: #4fc3f7 !important; font-family: "Share Tech Mono", monospace !important; font-size: 0.75rem !important; }
.Select-placeholder { color: #6b8fa3 !important; font-family: "Share Tech Mono", monospace !important; font-size: 0.75rem !important; }
.Select-input input { color: #4fc3f7 !important; font-family: "Share Tech Mono", monospace !important; }
.Select-arrow { border-top-color: #4fc3f7 !important; }
.Select-menu-outer { background: #0d1018 !important; border: 1px solid #1e2d3d !important; z-index: 999 !important; }
.Select-option { background: #0d1018 !important; color: #e8f4f8 !important; font-family: "Share Tech Mono", monospace !important; font-size: 0.75rem !important; }
.Select-option:hover, .Select-option.is-focused { background: #1e2d3d !important; color: #4fc3f7 !important; }
.Select-option.is-selected { background: #1e2d3d !important; color: #00e5ff !important; }
.dash-dropdown .Select.is-open .Select-control { background: #0d1018 !important; border-color: #4fc3f7 !important; }
.dash-table-container .dash-spreadsheet-container .dash-spreadsheet-inner td,
.dash-table-container .dash-spreadsheet-container .dash-spreadsheet-inner th {
  background: #0d1018 !important; color: #e8f4f8 !important;
  border-color: #1e2d3d !important; font-family: "Share Tech Mono", monospace !important;
  font-size: 0.7rem !important;
}
.dash-table-container .dash-spreadsheet-container .dash-spreadsheet-inner tr:hover td {
  background: #1e2d3d !important;
}
</style>
</head>
<body>
{%app_entry%}
<footer>
{%config%}
{%scripts%}
{%renderer%}
</footer>
</body>
</html>
'''

# ── Callbacks ──────────────────────────────────────────
def filt(cat, region, year, status):
    d = df.copy()
    if cat    != 'all': d = d[d['category'] == cat]
    if region != 'all': d = d[d['region']   == region]
    if year   != 'all': d = d[d['year']     == int(year)]
    if status != 'all': d = d[d['status']   == status]
    return d

@app.callback(
    [Output('kpi-row',      'children'),
     Output('rev-trend',    'figure'),
     Output('order-status', 'figure'),
     Output('cat-chart',    'figure'),
     Output('region-chart', 'figure'),
     Output('day-chart',    'figure'),
     Output('margin-chart', 'figure'),
     Output('aov-chart',    'figure'),
     Output('discount-chart','figure'),
     Output('monthly-heat', 'figure'),
     Output('top-products', 'figure'),
     Output('orders-table', 'children')],
    [Input('f-cat',    'value'),
     Input('f-region', 'value'),
     Input('f-year',   'value'),
     Input('f-status', 'value')]
)
def update(cat, region, year, status):
    d  = filt(cat, region, year, status)
    dc = d[d['status'] == 'completed']

    total_rev  = dc['revenue'].sum()
    total_pft  = dc['profit'].sum()
    total_ord  = len(dc)
    aov        = total_rev / total_ord if total_ord > 0 else 0
    margin     = total_pft / total_rev * 100 if total_rev > 0 else 0
    cancelled  = (d['status'] == 'cancelled').sum()

    # KPIs — FIXED: return list directly (no extra div/grid)
    kpis = [
        kpi('Revenue',      f'${total_rev:,.0f}',  'Completed orders',   C['blue']),
        kpi('Profit',       f'${total_pft:,.0f}',  'Net profit',         C['green']),
        kpi('Orders',       f'{total_ord:,}',       'Completed',          C['cyan']),
        kpi('Avg Order',    f'${aov:,.2f}',         'Per transaction',    C['gold']),
        kpi('Margin',       f'{margin:.1f}%',       'Profit margin',      C['orange']),
        kpi('Cancelled',    f'{cancelled:,}',       'Lost orders',        C['red']),
    ]

    # Revenue & Profit Trend
    monthly = dc.groupby('month').agg(
        revenue=('revenue', 'sum'),
        profit=('profit', 'sum'),
        orders=('id', 'count')
    ).reset_index().sort_values('month')

    rev_fig = go.Figure()
    rev_fig.add_trace(go.Scatter(
        x=monthly['month'], y=monthly['revenue'],
        name='Revenue', mode='lines+markers',
        line=dict(color=C['blue'], width=2.5),
        fill='tozeroy', fillcolor='rgba(79,195,247,0.08)',
        marker=dict(color=C['blue'], size=5)
    ))
    rev_fig.add_trace(go.Scatter(
        x=monthly['month'], y=monthly['profit'],
        name='Profit', mode='lines+markers',
        line=dict(color=C['green'], width=2.5),
        fill='tozeroy', fillcolor='rgba(0,230,118,0.06)',
        marker=dict(color=C['green'], size=5)
    ))
    rev_fig.add_trace(go.Bar(
        x=monthly['month'], y=monthly['orders'],
        name='Orders', yaxis='y2',
        marker=dict(color=C['muted'], opacity=0.25, line=dict(width=0))
    ))
    rl = cl(340, 'REVENUE & PROFIT TREND')
    rl['yaxis2'] = dict(overlaying='y', side='right', showgrid=False,
                        tickfont=dict(size=9, color=C['muted']))
    rl['xaxis']['tickangle'] = -30
    rl['xaxis']['tickfont']['size'] = 9
    rev_fig.update_layout(**rl)

    # Order status pie
    sc = d['status'].value_counts()
    status_fig = go.Figure(go.Pie(
        labels=sc.index, values=sc.values, hole=0.55,
        marker=dict(
            colors=[C['green'] if s == 'completed' else
                    C['gold']  if s == 'pending'   else C['red']
                    for s in sc.index],
            line=dict(width=0)
        ),
        textinfo='percent+label',
        textfont=dict(size=10, color=C['text'])
    ))
    status_fig.update_layout(**cl(340, 'ORDER STATUS'))

    # Category revenue
    cat_rev = dc.groupby('category')['revenue'].sum().sort_values(ascending=True)
    cat_fig = go.Figure(go.Bar(
        x=cat_rev.values, y=cat_rev.index, orientation='h',
        marker=dict(color=C['chart'][:len(cat_rev)], line=dict(width=0)),
        text=[f'${v/1000:.0f}K' for v in cat_rev.values],
        textposition='outside', textfont=dict(color=C['text'], size=9)
    ))
    cat_fig.update_layout(**cl(300, 'REVENUE BY CATEGORY'))

    # Region revenue
    reg_rev = dc.groupby('region')['revenue'].sum().sort_values(ascending=False)
    reg_fig = go.Figure(go.Bar(
        x=reg_rev.index, y=reg_rev.values,
        marker=dict(color=C['purple'], line=dict(width=0),
                    opacity=[0.5+0.5*(v/reg_rev.max()) for v in reg_rev.values]),
        text=[f'${v/1000:.0f}K' for v in reg_rev.values],
        textposition='outside', textfont=dict(color=C['text'], size=10)
    ))
    reg_fig.update_layout(**cl(300, 'REVENUE BY REGION'))

    # Day of week
    day_order = ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
    day_rev = dc.groupby('day_of_week')['revenue'].sum().reindex(day_order, fill_value=0)
    day_colors = [C['gold'] if d in ['Saturday','Sunday'] else C['blue']
                  for d in day_order]
    day_fig = go.Figure(go.Bar(
        x=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],
        y=day_rev.values,
        marker=dict(color=day_colors, line=dict(width=0)),
        text=[f'${v/1000:.0f}K' for v in day_rev.values],
        textposition='outside', textfont=dict(color=C['text'], size=9)
    ))
    day_fig.update_layout(**cl(300, 'REVENUE BY DAY OF WEEK'))

    # Profit margin by category
    cat_margin = dc.groupby('category').apply(
        lambda x: x['profit'].sum() / x['revenue'].sum() * 100
        if x['revenue'].sum() > 0 else 0
    ).sort_values(ascending=False)
    margin_fig = go.Figure(go.Bar(
        x=cat_margin.index, y=cat_margin.values,
        marker=dict(
            color=[C['green'] if v > 40 else C['gold'] if v > 30
                   else C['orange'] for v in cat_margin.values],
            line=dict(width=0)
        ),
        text=[f'{v:.1f}%' for v in cat_margin.values],
        textposition='outside', textfont=dict(color=C['text'], size=9)
    ))
    margin_fig.update_layout(**cl(300, 'PROFIT MARGIN BY CATEGORY'))

    # AOV by region
    aov_reg = dc.groupby('region').apply(
        lambda x: x['revenue'].sum() / len(x) if len(x) > 0 else 0
    ).sort_values(ascending=False)
    aov_fig = go.Figure(go.Bar(
        x=aov_reg.index, y=aov_reg.values,
        marker=dict(color=C['red'], line=dict(width=0),
                    opacity=[0.5+0.5*(v/aov_reg.max()) for v in aov_reg.values]),
        text=[f'${v:.0f}' for v in aov_reg.values],
        textposition='outside', textfont=dict(color=C['text'], size=10)
    ))
    aov_fig.update_layout(**cl(300, 'AVG ORDER VALUE BY REGION'))

    # Discount vs revenue scatter
    disc_df = dc[dc['discount_pct'] >= 0].copy()
    disc_grp = disc_df.groupby('discount_pct').agg(
        revenue=('revenue','mean'),
        count=('id','count')
    ).reset_index()
    disc_fig = go.Figure(go.Scatter(
        x=disc_grp['discount_pct'], y=disc_grp['revenue'],
        mode='markers',
        marker=dict(
            size=np.sqrt(disc_grp['count']) * 3,
            color=C['cyan'], opacity=0.7,
            line=dict(width=0)
        ),
        text=[f'Discount: {d}%<br>Avg Rev: ${r:.0f}<br>Orders: {c}'
              for d, r, c in zip(disc_grp['discount_pct'],
                                 disc_grp['revenue'], disc_grp['count'])],
        hoverinfo='text'
    ))
    disc_fig.update_layout(**cl(300, 'DISCOUNT % vs AVG REVENUE'))

    # Monthly revenue heatmap
    heat_df = dc.copy()
    heat_df['month_name'] = dc['order_date'].dt.strftime('%b')
    heat_df['yr'] = dc['order_date'].dt.year
    month_names = ['Jan','Feb','Mar','Apr','May','Jun',
                   'Jul','Aug','Sep','Oct','Nov','Dec']
    pivot = heat_df.groupby(['yr','month_name'])['revenue'].sum().unstack(fill_value=0)
    pivot = pivot.reindex(columns=month_names, fill_value=0)

    heat_fig = go.Figure(go.Heatmap(
        z=pivot.values,
        x=pivot.columns.tolist(),
        y=pivot.index.tolist(),
        colorscale=[[0,'#0d1018'],[0.3,C['blue']],[0.7,C['cyan']],[1,C['gold']]],
        text=[[f'${v/1000:.0f}K' for v in row] for row in pivot.values],
        texttemplate='%{text}',
        textfont=dict(size=9, color=C['text']),
        showscale=False,
        hoverongaps=False
    ))
    heat_fig.update_layout(**cl(280, 'MONTHLY REVENUE HEATMAP'))

    # Top 10 products
    top10 = dc.groupby('product_name')['revenue'].sum()\
              .sort_values(ascending=False).head(10)
    top_fig = go.Figure(go.Bar(
        x=top10.values[::-1], y=top10.index[::-1],
        orientation='h',
        marker=dict(color=C['chart'][:10], line=dict(width=0)),
        text=[f'${v/1000:.1f}K' for v in top10.values[::-1]],
        textposition='outside', textfont=dict(color=C['text'], size=9)
    ))
    top_fig.update_layout(**cl(280, 'TOP 10 PRODUCTS BY REVENUE'))

    # Recent orders table
    recent = d.sort_values('order_date', ascending=False).head(30)
    table = dash_table.DataTable(
        data=recent[[
            'id','product_name','category','region',
            'quantity','revenue','profit','status','order_date'
        ]].rename(columns={
            'id':'ID','product_name':'Product','category':'Category',
            'region':'Region','quantity':'Qty',
            'revenue':'Revenue','profit':'Profit',
            'status':'Status','order_date':'Date'
        }).assign(
            Revenue=lambda x: x['Revenue'].apply(lambda v: f'${v:.2f}'),
            Profit=lambda x: x['Profit'].apply(lambda v: f'${v:.2f}'),
            Date=lambda x: pd.to_datetime(x['Date']).dt.strftime('%Y-%m-%d %H:%M')
        ).to_dict('records'),
        columns=[{'name': c, 'id': c} for c in [
            'ID','Product','Category','Region',
            'Qty','Revenue','Profit','Status','Date'
        ]],
        style_table={'overflowX': 'auto'},
        style_cell={
            'background': C['panel2'], 'color': C['text'],
            'border': f'1px solid {C["line"]}',
            'fontFamily': 'Share Tech Mono',
            'fontSize': '0.68rem', 'padding': '8px 12px',
            'textAlign': 'left'
        },
        style_header={
            'background': C['panel'], 'color': C['muted'],
            'border': f'1px solid {C["line"]}',
            'fontWeight': '500', 'fontSize': '0.62rem',
            'letterSpacing': '0.1em'
        },
        style_data_conditional=[
            {'if': {'filter_query': '{Status} = "completed"'},
             'color': C['green']},
            {'if': {'filter_query': '{Status} = "cancelled"'},
             'color': C['red']},
            {'if': {'filter_query': '{Status} = "pending"'},
             'color': C['gold']},
        ],
        page_size=10, sort_action='native',
    )

    return (kpis, rev_fig, status_fig, cat_fig, reg_fig,
            day_fig, margin_fig, aov_fig, disc_fig,
            heat_fig, top_fig, table)

if __name__ == '__main__':
    app.run(debug=True, port=8052)