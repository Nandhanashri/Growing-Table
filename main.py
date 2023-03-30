import pandas as pd
import dash
from dash import dcc
from dash import html
from dash.dependencies import Input, Output, State
from dash import dash_table

df = pd.read_csv('PO_Data_Summary_Out.csv')
df = df.reset_index().rename(columns={"index": "id"})

app = dash.Dash(__name__)

app.layout = html.Div([
    dcc.Dropdown(
        id='vendor-name-dropdown',
        options=[{'label': i, 'value': i} for i in df['Vendor Name'].unique()],
        placeholder="Select a vendor"
    ),
    html.Br(),
    dash_table.DataTable(
        id='summary-table',
        columns=[
            {'name': 'ItemGroup', 'id': 'ItemGroup'},
            {'name': 'Location', 'id': 'Location'},
            {'name': 'PO-Week-Date', 'id': 'PO-Week-Date'},
            {'name': 'Wos_mean', 'id': 'Wos_mean'},
            {'name': 'Wos_max', 'id': 'Wos_max'},
            {'name': 'Wos_min', 'id': 'Wos_min'},
            {'name': 'PO_index_count', 'id': 'PO_index_count'}
        ],
        filter_action='native',
        style_cell={'textAlign': 'center', 'fontSize': 14, 'font-family': 'Helvetica'},
        style_header={'backgroundColor': 'lightgrey', 'fontWeight': 'bold'},
        page_size=15
    ),
    html.Br(),
    dash_table.DataTable(
        id='details-table',
        columns=[{"name": i, "id": i} for i in df.columns],
        data=[],
        filter_action='native',
        sort_action='native',
        page_action='native',
        page_size=40
    )
])

#add callback function for the summary table
@app.callback(
    Output('details-table', 'data'),
    Input('summary-table', 'active_cell'),
    State('summary-table', 'data')
)
def update_details_table(active_cell, summary_table_data):
    if active_cell is not None:
        selected_item_group = summary_table_data[active_cell['row_id']]['ItemGroup']
        Date = summary_table_data[active_cell['row_id']]['PO-Week-Date']
        Location = summary_table_data[active_cell['row_id']]['Location']
        details_data = df[(df['ItemGroup'] == selected_item_group) & (df['PO-Week-Date'] == Date) & (df['Location'] == Location)].to_dict('records')
        return details_data
    else:
        return []


@app.callback(
    Output('summary-table', 'data'),
    Input('vendor-name-dropdown', 'value'))
def update_summary_table(vendor_name):
    if vendor_name is None:
        return []
    else:
        filtered_df = df[df['Vendor Name'] == vendor_name]
        summary_df = filtered_df.groupby(['ItemGroup', 'Location', 'PO-Week-Date']).agg({'Wos': ['mean','max','min'],'PO-index': 'count'}).reset_index()
        summary_df.columns = summary_df.columns.droplevel(0)
        summary_df.columns = ['ItemGroup', 'Location', 'PO-Week-Date', 'Wos_mean','Wos_max','Wos_min','PO_index_count']
        summary_df = summary_df.reset_index().rename(columns={"index": "id"})
        return summary_df.to_dict('records')

if __name__ == '__main__':
    app.run_server(debug=True)
