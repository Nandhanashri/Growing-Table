import pandas as pd
import dash
from dash import dcc
from dash import html
from dash.dependencies import Input, Output, State
from dash import dash_table
import csv
import os


with open("removed_data.csv", 'w') as file:
    print(' ')
file.close()
with open("edited_data.csv", 'w') as file:
    print(' ')
file.close()

df = pd.read_csv('PO_Data_Summary_Out.csv')
df = df.reset_index().rename(columns={"index": "id"})

app = dash.Dash(__name__)

app.layout = html.Div([
    dcc.Tabs(id='tabs', value='tab-1', children=[
    dcc.Tab(label='Vendor Selection', value='tab-1', children=[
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
            {'name': 'Site', 'id': 'Location'},
            {'name': 'PO-Week-Date', 'id': 'PO-Week-Date'},
            {'name': 'WOS-Mean', 'id': 'Wos-mean'},
            {'name': 'WOS-Max', 'id': 'Wos-max'},
            {'name': 'WOS-Min', 'id': 'Wos-min'},
            {'name': 'POs-count', 'id': 'PO-index-count'}
        ],
        filter_action='native',
        style_cell={'textAlign': 'center', 'fontSize': 14, 'font-family': 'Helvetica'},
        style_header={'backgroundColor': 'lightgrey', 'fontWeight': 'bold'},
        page_size=15
    ),
]),
    dcc.Tab(label="PO Aggregate", children=[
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
            {'name': 'Site', 'id': 'Location'},
            {'name': 'PO-Week-Date', 'id': 'PO-Week-Date'},
            {'name': 'WOS-Mean', 'id': 'Wos-mean'},
            {'name': 'WOS-Max', 'id': 'Wos-max'},
            {'name': 'WOS-Min', 'id': 'Wos-min'},
            {'name': 'Item-Count', 'id': 'PO-index-count'}
        ],
        filter_action='native',
        row_deletable=True,
        style_cell={'textAlign': 'center', 'fontSize': 14, 'font-family': 'Helvetica'},
        style_header={'backgroundColor': 'lightgrey', 'fontWeight': 'bold'},
        page_size=20
    ),
]),
    dcc.Tab(label="PO Data", children=[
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
            {'name': 'Site', 'id': 'Location', 'editable': False},
            {'name': 'Item_Site', 'id': 'Item_location', 'editable': False},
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
            {'name': 'GapPercent', 'id': 'GapPercen', 'editable': False},
            {'name': ' TotInv', 'id': ' TotInv', 'editable': False},
            {'name': 'Demand', 'id': 'Demand', 'editable': False},
            {'name': 'WOS', 'id': 'Wos', 'editable': False},
        ],
        data=[],
        filter_action='native',
        style_cell={'textAlign': 'center', 'fontSize': 14, 'font-family': 'Helvetica'},
        style_header={'backgroundColor': 'lightgrey', 'fontWeight': 'bold'},
        page_size=20
    ),
    dcc.Store(id='intermediate-value2'),
    html.Div(id='total-volume-output'),
    html.Button('Discard', id='discard-button',n_clicks=0,
                style={'font-size': '20px',
                       'padding': '10px 10px',
                       'fontWeight': 'bold'}),
    html.Div(id='output'),
    html.Button('SAVE CHANGES', id='save_changes', n_clicks=0,
                style={'font-size': '20px',
                       'padding': '10px 10px',
                       'fontWeight': 'bold'}),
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

@app.callback(
    Output('save_changes', 'n_clicks'),
    Input('save_changes', 'n_clicks'))
def save_changes(n_clicks):
    if (n_clicks == 1):
        original = pd.read_csv('PO_Data_Summary_Out.csv')
        original = original.round(2)
        col_name = ['unnamed1', 'unnamed2', 'ItemGroup', 'Item', 'Location', 'Item_location', 'Article Desc', 'Vendor Id','Vendor Name', 'PO-index', 'PO-Week-Date', 'PO-Week', 'PO-Year', 'POs', 'Volume', 'Cost', 'GapPercen','TotInv', 'Demand', 'Wos']
        removed = pd.read_csv('removed_data.csv', names=col_name, header=None)
        removed = removed.drop(['unnamed1', 'unnamed2'], axis=1)
        edited = pd.read_csv('edited_data.csv', names=col_name, header=None)
        edited = edited.drop(['unnamed1', 'unnamed2'], axis=1)
        updated = []
        flag1 = 0
        flag2 = 0

        for i in range(0, len(original)):
            for j in range(0, len(removed)):
                if ((original.loc[i][0] == removed.loc[j][0]) & (original.loc[i][1] == removed.loc[j][1]) & (original.loc[i][2] == removed.loc[j][2]) & (original.loc[i][3] == removed.loc[j][3]) & (original.loc[i][4] == removed.loc[j][4]) & (original.loc[i][5] == removed.loc[j][5]) & (original.loc[i][6] == removed.loc[j][6]) & (original.loc[i][7] == removed.loc[j][7]) & (original.loc[i][8] == removed.loc[j][8]) & (original.loc[i][9] == removed.loc[j][9]) & (original.loc[i][10] == removed.loc[j][10]) & (original.loc[i][11] == removed.loc[j][11]) & (original.loc[i][12] == removed.loc[j][12]) & (original.loc[i][13] == removed.loc[j][13]) & (original.loc[i][14] == removed.loc[j][14]) & (original.loc[i][15] == removed.loc[j][15]) & (original.loc[i][16] == removed.loc[j][16]) & (original.loc[i][17] == removed.loc[j][17])):
                    flag1 = 1
            for k in range(0, len(edited)):
                if ((original.loc[i][0] == edited.loc[k][0]) & (original.loc[i][1] == edited.loc[k][1]) & (original.loc[i][2] == edited.loc[k][2]) & (original.loc[i][3] == edited.loc[k][3]) & (original.loc[i][4] == edited.loc[k][4]) & (original.loc[i][5] == edited.loc[k][5]) & (original.loc[i][6] == edited.loc[k][6]) & (original.loc[i][7] == edited.loc[k][7]) & (original.loc[i][8] == edited.loc[k][8]) & (original.loc[i][9] == edited.loc[k][9]) & (original.loc[i][10] == edited.loc[k][10]) & (original.loc[i][11] != edited.loc[k][11]) & (original.loc[i][12] == edited.loc[k][12]) & (original.loc[i][13] == edited.loc[k][13]) & (original.loc[i][14] == edited.loc[k][14]) & (original.loc[i][15] == edited.loc[k][15]) & (original.loc[i][16] == edited.loc[k][16]) & (original.loc[i][17] == edited.loc[k][17])):
                    # edited
                    updated = updated + [edited.loc[[k]].values.flatten().tolist()]
                    flag2 = 1
            if (flag1 != 1) & (flag2 != 1):
                # unchanged
                updated = updated + [original.loc[[i]].values.flatten().tolist()]
            flag1 = 0
            flag2 = 0

        updated = pd.DataFrame(updated)
        with open('updated.csv', 'w') as f:
            updated.to_csv(f, header=False)
    return 0

@app.callback(Output('output', 'children'),
              [Input('discard-button', 'n_clicks')])
def delete_files(n_clicks):
    if n_clicks:
        try:
            os.remove('removed_data.csv')
            os.remove('edited_data.csv')
            return 'Files deleted successfully!'
        except Exception as e:
            return f'Error deleting files: {e}'

if __name__ == '__main__':
    app.run_server(debug=True)