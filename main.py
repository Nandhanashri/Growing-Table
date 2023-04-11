import pandas as pd
import dash
from dash import dcc
from dash import html
from dash.dependencies import Input, Output, State
from dash import dash_table
import csv

#1
with open("removed_data.csv", 'w') as file:
    print('csv file created')
file.close()
with open("edited_data.csv", 'w') as file:
    print('csv file created')
file.close()

df = pd.read_csv('PO_Data_Summary_Out.csv')
df = df.reset_index().rename(columns={"index": "id"})

app = dash.Dash(__name__)

app.layout = html.Div([
    dcc.Tabs(id='tabs', value='tab-1', children=[
    dcc.Tab(label='Summary Table 1', value='tab-1', children=[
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
            {'name': 'Wos-mean', 'id': 'Wos-mean'},
            {'name': 'Wos-max', 'id': 'Wos-max'},
            {'name': 'Wos-min', 'id': 'Wos-min'},
            {'name': 'PO-index-count', 'id': 'PO-index-count'}
        ],
        filter_action='native',
        style_cell={'textAlign': 'center', 'fontSize': 14, 'font-family': 'Helvetica'},
        style_header={'backgroundColor': 'lightgrey', 'fontWeight': 'bold'},
        page_size=15
    ),
]),
    dcc.Tab(label="Summary Table 2", children=[
    html.Button('PUBLISH', id='publish1', n_clicks=0,
                style={'position': 'absolute',
                       'right': '10px',
                       'z-index': '1',
                       'top': '10px',
                       'font-size': '20px',
                       'padding': '10px 10px',
                       'fontWeight': 'bold'}
                ),
    html.Br(),
    dash_table.DataTable(
        id='summary2-table',
        columns=[
            {'name': 'PO-index', 'id': 'PO-index'},
            {'name': 'ItemGroup', 'id': 'ItemGroup'},
            {'name': 'Location', 'id': 'Location'},
            {'name': 'PO-Week-Date', 'id': 'PO-Week-Date'},
            {'name': 'Wos-mean', 'id': 'Wos-mean'},
            {'name': 'Wos-max', 'id': 'Wos-max'},
            {'name': 'Wos-min', 'id': 'Wos-min'},
            {'name': 'PO-index-count', 'id': 'PO-index-count'}
        ],
        filter_action='native',
        row_deletable=True,
        style_cell={'textAlign': 'center', 'fontSize': 14, 'font-family': 'Helvetica'},
        style_header={'backgroundColor': 'lightgrey', 'fontWeight': 'bold'},
        page_size=20
    ),
]),
    dcc.Tab(label="Details Table", children=[
    html.Button('PUBLISH', id='publish2', n_clicks=0,
                style={'position': 'absolute',
                       'right': '10px',
                       'z-index': '1',
                       'top': '10px',
                       'font-size': '20px',
                       'padding': '10px 10px',
                       'fontWeight': 'bold'}
                ),
    dcc.Store(id='intermediate-value'),
    html.Br(),
    dash_table.DataTable(
        id='details-table',
        columns=[
            {'name': 'ItemGroup', 'id': 'ItemGroup', 'editable': False},
            {'name': 'Item', 'id': 'Item', 'editable': False},
            {'name': 'Location', 'id': 'Location', 'editable': False},
            {'name': 'Item_location', 'id': 'Item_location', 'editable': False},
            {'name': 'Article Desc', 'id': 'Article Desc', 'editable': False},
            {'name': 'Vendor Id', 'id': 'Vendor Id', 'editable': False},
            {'name': 'Vendor Name', 'id': 'Vendor Name', 'editable': False},
            {'name': 'PO-index', 'id': 'PO-index', 'editable': False},
            {'name': 'PO-Week-Date', 'id': 'PO-Week-Date', 'editable': False},
            {'name': 'PO-Week', 'id': 'PO-Week', 'editable': False},
            {'name': 'PO-Year', 'id': 'PO-Year', 'editable': False},
            {'name': 'POs', 'id': 'POs', 'editable': True},
            {'name': 'Volume', 'id': 'Volume', 'editable': False},
            {'name': 'Cost', 'id': 'Cost', 'editable': False},
            {'name': 'GapPercen', 'id': 'GapPercen', 'editable': False},
            {'name': ' TotInv', 'id': ' TotInv', 'editable': False},
            {'name': 'Demand', 'id': 'Demand', 'editable': False},
            {'name': 'Wos', 'id': 'Wos', 'editable': False},
        ],
        data=[],
        filter_action='native',
        style_cell={'textAlign': 'center', 'fontSize': 14, 'font-family': 'Helvetica'},
        style_header={'backgroundColor': 'lightgrey', 'fontWeight': 'bold'},
        page_size=20
    ),
    dcc.Store(id='intermediate-value2'),
    html.Div(id='total-volume-output'),
]),
]),
])

@app.callback(
    Output('summary-table', 'data'),
    Input('vendor-name-dropdown', 'value'))
def update_summary_table(vendor_name):
    if vendor_name is None:
        return []
    else:
        filtered_df = df[df['Vendor Name'] == vendor_name]
        summary_df = filtered_df.groupby(['ItemGroup', 'Location', 'PO-Week-Date']).agg({'Wos': ['mean','max','min'],'PO-index': 'nunique'}).reset_index()
        summary_df.columns = summary_df.columns.droplevel(0)
        summary_df.columns = ['ItemGroup', 'Location', 'PO-Week-Date', 'Wos-mean','Wos-max','Wos-min','PO-index-count']
        summary_df = summary_df.reset_index().rename(columns={"index": "id"})
        return summary_df.round(2).to_dict('records')

@app.callback(
    Output('summary2-table', 'data'),
    Input('summary-table', 'active_cell'),
    State('summary-table', 'data')
)
def update_summary2_table(active_cell, summary_table_data):
    if active_cell is not None:
        selected_item_group = summary_table_data[active_cell['row_id']]['ItemGroup']
        Date = summary_table_data[active_cell['row_id']]['PO-Week-Date']
        Location = summary_table_data[active_cell['row_id']]['Location']
        filtered_df = df[(df['ItemGroup'] == selected_item_group) & (df['PO-Week-Date'] == Date) & (df['Location'] == Location)]
        summary_df = filtered_df.groupby(['PO-index', 'ItemGroup', 'Location', 'PO-Week-Date']).agg({'Wos': ['mean', 'max', 'min', 'count']}).reset_index()
        summary_df.columns = summary_df.columns.droplevel(0)
        summary_df.columns = ['PO-index','ItemGroup', 'Location', 'PO-Week-Date','Wos-mean', 'Wos-max', 'Wos-min', 'PO-index-count']
        return summary_df.round(2).to_dict('records')
    else:
        return []

@app.callback(
    Output('details-table', 'data'),
    Input('summary2-table', 'active_cell'),
    Input('summary2-table', 'data')
)
def update_details_table(active_cell, summary_table_data):
    if (active_cell is not None):
        selected_item_group = summary_table_data[active_cell['row']]['ItemGroup']
        Date = summary_table_data[active_cell['row']]['PO-Week-Date']
        Location = summary_table_data[active_cell['row']]['Location']
        PO_index = summary_table_data[active_cell['row']]['PO-index']
        details_data = df[(df['ItemGroup'] == selected_item_group) & (df['PO-Week-Date'] == Date) & (df['Location'] == Location) & (df['PO-index'] == PO_index)]
        return details_data.round(2).to_dict('records')
    else:
        return []

@app.callback(
    Output('intermediate-value2', 'data'),
    Input('details-table', 'data_timestamp'),
    Input('details-table', 'data'),
    Input('intermediate-value2', 'data'),
    State('details-table', 'data_previous'))
def save_edited_rows(time, data, df_edited, data_previous):
    if (time is not None) & (data != []) & (df_edited is not None) & (data_previous is not None):
        if df_edited is None:
            df_edited = []
        current_data = pd.DataFrame(data)
        previous_data = pd.DataFrame(data_previous)
        diff_poss = current_data['POs'] != previous_data['POs']
        edited_data = current_data[diff_poss]
        edited_data = edited_data.round(2).to_dict('records')
        df_edited = df_edited + edited_data
        return df_edited
    else:
        return  []

@app.callback(
    Output('intermediate-value', 'data'),
    Input('summary2-table', 'data_timestamp'),
    State('summary2-table', 'data'),
    State('summary2-table', 'data_previous'),
    Input('intermediate-value', 'data'))
def show_removed_rows(time,current, previous,df_deleted):
    if (time is not None) & (current is not None) & (previous is not None) & (df_deleted is not None):
        if df_deleted is None:
            df_deleted = []
        for row in previous:
            if row not in current:
                selected_item_group = row['ItemGroup']
                Date = row['PO-Week-Date']
                Location = row['Location']
                PO_index = row['PO-index']
                details_data = df[(df['ItemGroup'] == selected_item_group) & (df['PO-Week-Date'] == Date) & (df['Location'] == Location) & (df['PO-index'] == PO_index)]
                details_data = details_data.round(2).to_dict('records')
                df_deleted = df_deleted + details_data
        return df_deleted
    else:
        return []

@app.callback(
    Output('publish1', 'n_clicks'),
    Output('publish2', 'n_clicks'),
    Input('publish1', 'n_clicks'),
    Input('publish2', 'n_clicks'),
    Input('intermediate-value', 'data'),
    Input('intermediate-value2', 'data'))
def update_csv(n_clicks1,n_clicks2,df_deleted,df_edited):
    if (n_clicks1 == 1):
        df_deleted = pd.DataFrame(df_deleted)
        with open('removed_data.csv', 'w') as f:
            df_deleted.to_csv(f, header=False)
    elif (n_clicks2 == 1):
        df_edited = pd.DataFrame(df_edited)
        with open('edited_data.csv', 'w') as f:
            df_edited.to_csv(f, header=False)
    return 0,0

@app.callback(
    Output('total-volume-output', 'children'),
    Input('details-table', 'data'))
def display_total_volume(table_data):
    total_volume = sum(int(row['POs']) * row['Volume'] for row in table_data)
    return f'Total Volume: {total_volume:.2f}'


if __name__ == '__main__':
    app.run_server(debug=True)