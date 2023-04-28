import pandas as pd
import dash
from dash import dcc
from dash import html
from dash.dependencies import Input, Output, State
from dash import dash_table
import os
import flask
import csv
import plotly.express as px
from dash.exceptions import PreventUpdate


with open("removed_data.csv", 'w') as file:
    print(' ')
file.close()
with open("edited_data.csv", 'w') as file:
    print(' ')
file.close()

df = pd.read_csv('Data_Upload.csv')

df = df.reset_index().rename(columns={"index": "id"})


app = dash.Dash(__name__, suppress_callback_exceptions=True)

app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    html.Div(id='page-content')
])

page_1_layout = html.Div([
    dcc.Tabs(id='tabs', value='tab-1', children=[
    dcc.Tab(label='Vendor Selection',className='tab-style', selected_className='selected-tab-style', value='tab-1', children=[
    dcc.Dropdown(
        id='planner-dropdown',className='dropdown-class',
        options=[{'label': i, 'value': i} for i in df['Planner'].unique()],
        placeholder="Select a Planner"
    ),
    dcc.Dropdown(
        id='vendor-name-dropdown',className='dropdown-class',
        placeholder="Select a vendor"
    ),
    html.Br(),
    dash_table.DataTable(
        id='summary-table',
        columns=[
            {'name': 'ItemGroup', 'id': 'ItemGroup'},
            {'name': 'Site', 'id': 'Loc'},
            {'name': 'PO_Week_Date', 'id': 'PO_Week_Date'},
            {'name': 'WOS_Mean', 'id': 'Wos_mean'},
            {'name': 'WOS_Max', 'id': 'Wos_max'},
            {'name': 'WOS_Min', 'id': 'Wos_min'},
            {'name': 'POs_count', 'id': 'PO_index_count'}
        ],
        filter_action='native',
        style_cell={'textAlign': 'center', 'fontSize': 14, 'font-family': 'Helvetica'},
        style_header={'backgroundColor': 'lightgrey', 'fontWeight': 'bold'},
        page_size=15
    ),
    html.Br(),
    dcc.Dropdown(
            options=[{'label': 'Wos_mean', 'value': 'Wos_mean'},{'label': 'Wos_max', 'value': 'Wos_max'},{'label': 'Wos_min', 'value': 'Wos_min'}],
            placeholder="Select a Y axis",
            id='graph-dropdown',className='dropdown-class'
                ),
    dcc.Graph(id='wos-graph'),
]),
    dcc.Tab(label="PO Aggregate", className='tab-style', selected_className='selected-tab-style',children=[
    html.Button('PUBLISH', id='publish1', n_clicks=0,
                style={
                       'fontWeight': 'bold'}
                ),
    html.Br(),
    dash_table.DataTable(
        id='summary2-table',
        columns=[
            {'name': 'PO_index', 'id': 'PO_index'},
            {'name': 'ItemGroup', 'id': 'ItemGroup'},
            {'name': 'Site', 'id': 'Loc'},
            {'name': 'PO_Week_Date', 'id': 'PO_Week_Date'},
            {'name': 'WOS_Mean', 'id': 'Wos_mean'},
            {'name': 'WOS_Max', 'id': 'Wos_max'},
            {'name': 'WOS_Min', 'id': 'Wos_min'},
            {'name': 'Item_Count', 'id': 'PO_index_count'}
        ],
        filter_action='native',
        row_deletable=True,
        style_cell={'textAlign': 'center', 'fontSize': 14, 'font-family': 'Helvetica'},
        style_header={'backgroundColor': 'lightgrey', 'fontWeight': 'bold'},
        page_size=20
    ),
]),
    dcc.Tab(label="PO Data",className='tab-style', selected_className='selected-tab-style', children=[
    html.Button('PUBLISH', id='publish2', n_clicks=0,
                style={
                       'fontWeight': 'bold'}
                ),
    dcc.Store(id='intermediate-value'),
    html.Br(),
    dash_table.DataTable(
        id='details-table',
        columns=[
            {'name': 'RunDate', 'id': 'RunDate', 'editable': False},
            {'name': 'Planner', 'id': 'Planner', 'editable': False},
            {'name': 'ItemGroup', 'id': 'ItemGroup', 'editable': False},
            {'name': 'Family_Code', 'id': 'Family_Code', 'editable': False},
            {'name': 'Item', 'id': 'Item', 'editable': False},
            {'name': 'Loc', 'id': 'Loc', 'editable': False},
            {'name': 'Article_Desc', 'id': 'Article_Desc', 'editable': False},
            {'name': 'Vendor_Id', 'id': 'Vendor_Id', 'editable': False},
            {'name': 'Vendor_Name', 'id': 'Vendor_Name', 'editable': False},
            {'name': 'PO_index', 'id': 'PO_index', 'editable': False},
            {'name': 'PO_Week_Date', 'id': 'PO_Week_Date', 'editable': False},
            {'name': 'PO_Week', 'id': 'PO_Week', 'editable': False},
            {'name': 'PO_Year', 'id': 'PO_Year', 'editable': False},
            {'name': 'POs', 'id': 'POs', 'editable': True},
            {'name': 'Volume', 'id': 'Volume', 'editable': False},
            {'name': 'Wos', 'id': 'Wos', 'editable': False},
            {'name': 'Global_Index', 'id': 'Global_Index', 'editable': False},
            {'name': 'PO_Volume', 'id': 'PO_Volume', 'editable': False},
        ],
        data=[],
        filter_action='native',
        style_cell={'textAlign': 'center', 'fontSize': 14, 'font-family': 'Helvetica'},
        style_header={'backgroundColor': 'lightgrey', 'fontWeight': 'bold'},
        page_size=20
    ),
    dcc.Store(id='intermediate-value2'),
    html.Br(),
    #html.Div(id='total-volume-output'),
    html.Br(),
    html.Button('Discard', id='discard-button', n_clicks=0,style={'fontWeight': 'bold'}),
    html.Button('SAVE CHANGES', id='save_changes', n_clicks=0,style={'fontWeight': 'bold'}),
    dcc.Link(html.Button('QUIT ', id='quit_button', n_clicks=0,style={'fontWeight': 'bold'}), href='/page-2'),
    html.Div(id='output'),
    html.Div(id='outputt'),
]),
]),
])

#Callback function for grouping vendor values corresponding to the selected planner value
@app.callback(
    Output('vendor-name-dropdown', 'options'),
    Input('planner-dropdown', 'value'))
def update_vendor_name_dropdown(planner_name):
    filtered_df = df[df['Planner'] == planner_name]
    options = [{'label': i, 'value': i} for i in filtered_df['Vendor_Name'].unique()]
    return options

#Callback function to display the table in vendor selection tab corresponding to the selected vendor value
@app.callback(
    Output('summary-table', 'data'),
    Input('vendor-name-dropdown', 'value'))
def update_summary_table(vendor_name):
    if vendor_name is None:
        return []
    else:
        filtered_df = df[df['Vendor_Name'] == vendor_name]
        summary_df = filtered_df.groupby(['ItemGroup', 'Loc', 'PO_Week_Date']).agg({'Wos': ['mean','max','min'],'PO_index': 'nunique'}).reset_index()
        summary_df.columns = summary_df.columns.droplevel(0)
        summary_df.columns = ['ItemGroup', 'Loc', 'PO_Week_Date', 'Wos_mean','Wos_max','Wos_min','PO_index_count']
        summary_df = summary_df.reset_index().rename(columns={"index": "id"})
        return summary_df.round(2).to_dict('records')

#Callback function for displaying the graph for the table in Vendor selection tab
@app.callback(
    Output('wos-graph', 'figure'),
    Input('summary-table', 'data'),
    Input('graph-dropdown','value'))
def update_graph(data,value):
    if not data:
        return {}
    df = pd.DataFrame(data)
    df['group_site_location'] = df['ItemGroup'] + ' ' + df['Loc'].astype(str) + ' ' + df['PO_Week_Date'].astype(str)

    # Create a line graph with x-axis as group_site_location and y-axis as wos_mean
    fig = px.line(df, x='group_site_location', y=value)
    # Customize the graph layout
    fig.update_layout(
        title='WOS by Group, Site, and Location',
        xaxis_title='Group, Site, and Location',
        yaxis_title=value,
        hovermode='x'
    )
    return fig

#Callback function for displaying the table in PO Aggregate tab according to the selected cell in the vendor selection tab
@app.callback(
    Output('summary2-table', 'data'),
    Input('summary-table', 'active_cell'),
    State('summary-table', 'data')
)
def update_summary2_table(active_cell, summary_table_data):
    if active_cell is not None:
        selected_item_group = summary_table_data[active_cell['row_id']]['ItemGroup']
        Date = summary_table_data[active_cell['row_id']]['PO_Week_Date']
        Location = summary_table_data[active_cell['row_id']]['Loc']
        filtered_df = df[(df['ItemGroup'] == selected_item_group) & (df['PO_Week_Date'] == Date) & (df['Loc'] == Location)]
        summary_df = filtered_df.groupby(['PO_index', 'ItemGroup', 'Loc', 'PO_Week_Date']).agg({'Wos': ['mean', 'max', 'min', 'count']}).reset_index()
        summary_df.columns = summary_df.columns.droplevel(0)
        summary_df.columns = ['PO_index','ItemGroup', 'Loc', 'PO_Week_Date','Wos_mean', 'Wos_max', 'Wos_min', 'PO_index_count']
        return summary_df.round(2).to_dict('records')
    else:
        return []

# #Callback function for displaying the table in PO Data tab according to the selected cell in the PO Aggregate  tab
# @app.callback(
#     Output('details-table', 'data'),
#     Input('summary2-table', 'active_cell'),
#     Input('summary2-table', 'data')
# )
# def update_details_table(active_cell, summary_table_data):
#     if (active_cell is not None):
#         selected_item_group = summary_table_data[active_cell['row']]['ItemGroup']
#         Date = summary_table_data[active_cell['row']]['PO_Week_Date']
#         Location = summary_table_data[active_cell['row']]['Loc']
#         PO_index = summary_table_data[active_cell['row']]['PO_index']
#         details_data = df[(df['ItemGroup'] == selected_item_group) & (df['PO_Week_Date'] == Date) & (df['Loc'] == Location) & (df['PO_index'] == PO_index)]
#         return details_data.round(2).to_dict('records')
#     else:
#         return []

# #Callback function for getting the edited rows from the table in PO Data tab
# @app.callback(
#     Output('intermediate-value2', 'data'),
#     Input('details-table', 'data_timestamp'),
#     Input('details-table', 'data'),
#     Input('intermediate-value2', 'data'),
#     State('details-table', 'data_previous'))
# def save_edited_rows(time, data, df_edited, data_previous):
#     if (time is not None) & (data != []) & (df_edited is not None) & (data_previous is not None):
#         if df_edited is None:
#             df_edited = []
#         current_data = pd.DataFrame(data)
#         previous_data = pd.DataFrame(data_previous)
#         diff_poss = current_data['POs'] != previous_data['POs']
#         edited_data = current_data[diff_poss]
#         edited_data = edited_data.round(2).to_dict('records')
#         df_edited = df_edited + edited_data
#         return df_edited
#     else:
#         return  []

@app.callback(
    Output('details-table', 'data'),
    Output('intermediate-value2', 'data'),
    Input('summary2-table', 'active_cell'),
    Input('summary2-table', 'data'),
    Input('details-table', 'data_timestamp'),
    Input('details-table', 'data'),
    Input('intermediate-value2', 'data'),
    State('details-table', 'data_previous')
)
def update_details_table(active_cell,summary_table_data,time,data,df_edited,data_previous):
    if (active_cell is not None) & (time is None ):
        selected_item_group = summary_table_data[active_cell['row']]['ItemGroup']
        Date = summary_table_data[active_cell['row']]['PO_Week_Date']
        Location = summary_table_data[active_cell['row']]['Loc']
        PO_index = summary_table_data[active_cell['row']]['PO_index']
        details_data = df[(df['ItemGroup'] == selected_item_group) & (df['PO_Week_Date'] == Date) & (df['Loc'] == Location) & (df['PO_index'] == PO_index)]
        return details_data.round(2).to_dict('records'), None
    elif  (time is not None) & (data != []) & (data_previous is not None):
        if df_edited is None:
            df_edited = []
        current_data = pd.DataFrame(data)
        previous_data = pd.DataFrame(data_previous)
        diff_poss = current_data['POs'] != previous_data['POs']
        edited_data = current_data[diff_poss]
        edited_data = edited_data.round(2).to_dict('records')
        df_edited = df_edited + edited_data
        a=0
        for row in data:
            a +=int(row['POs'])*(row['Volume']/int(row['POs']))
        current_data['PO_Volume'] = a
        return current_data.to_dict('records'),df_edited
    else:
        return [],[]

#Callback function for getting the deleted rows from PO Aggregate tab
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
                Date = row['PO_Week_Date']
                Location = row['Loc']
                PO_index = row['PO_index']
                details_data = df[(df['ItemGroup'] == selected_item_group) & (df['PO_Week_Date'] == Date) & (df['Loc'] == Location) & (df['PO_index'] == PO_index)]
                details_data = details_data.round(2).to_dict('records')
                df_deleted = df_deleted + details_data
        return df_deleted
    else:
        return []

#Callback function for saving the edited and deleted rows in two separate .csv files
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

# @app.callback(
#     Output('total-volume-output', 'children'),
#     Input('details-table', 'data'))
# def display_total_volume(table_data):
#     total_volume = sum(int(row['POs']) * row['Volume'] for row in table_data)
#     return f'Total Volume: {total_volume:.2f}'

#Callback function for comparing the changes made with parent data file and creating a updated csv file
@app.callback(
    Output('save_changes', 'n_clicks'),
    Input('save_changes', 'n_clicks'))
def save_changes(n_clicks):
    if (n_clicks == 1):
        original = pd.read_csv('Data_Upload.csv')
        original = original.round(2)
        col_name = ['unnamed1', 'unnamed2', 'RunDate','Planner','ItemGroup','Family_Code','Item','Loc','Article_Desc','Vendor_Id','Vendor_Name','PO_index','PO_Week_Date','PO_Week','PO_Year','POs','Volume','Wos','Global_Index','PO_Volume']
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
                if ((original.loc[i][0] == edited.loc[k][0]) & (original.loc[i][1] == edited.loc[k][1]) & (original.loc[i][2] == edited.loc[k][2]) & (original.loc[i][3] == edited.loc[k][3]) & (original.loc[i][4] == edited.loc[k][4]) & (original.loc[i][5] == edited.loc[k][5]) & (original.loc[i][6] == edited.loc[k][6]) & (original.loc[i][7] == edited.loc[k][7]) & (original.loc[i][8] == edited.loc[k][8]) & (original.loc[i][9] == edited.loc[k][9]) & (original.loc[i][10] == edited.loc[k][10]) & (original.loc[i][11] == edited.loc[k][11]) & (original.loc[i][12] == edited.loc[k][12]) & (original.loc[i][13] != edited.loc[k][13]) & (original.loc[i][14] == edited.loc[k][14]) & (original.loc[i][15] == edited.loc[k][15]) & (original.loc[i][16] == edited.loc[k][16]) & (original.loc[i][17] == edited.loc[k][17])):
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

#Callback to remove csv files containing the edited and removed on clicking discard button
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

page_2_layout = html.Div([
    html.H1('Thankyou'),
    html.Br(),
    html.Div(id='page-2-content'),
])

#Callback function for displaying thank you message when app is closed
@app.callback(Output('page-content', 'children'),
              [Input('url', 'pathname')])
def display_page(pathname):
    if pathname == '/page-2':
        return page_2_layout
    else:
        return page_1_layout


if __name__ == '__main__':
    app.run_server(debug=True)

