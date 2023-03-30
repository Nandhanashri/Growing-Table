import pandas as pd
import dash
from dash import dcc
from dash import html
from dash.dependencies import Input, Output,State
from dash import dash_table
import numpy as np
from dash.dash_table.Format import Format, Scheme
import csv

with open("removed_data.csv", 'w') as file:
    print('csv file created')
file.close()
with open("edited_data.csv", 'w') as file:
    print('csv file created')
file.close()

pd.options.display.float_format = '{:.2f}'.format

df = pd.read_csv('PO_Data_out.csv')
df2 = pd.DataFrame({'ItemGroup': [],'PO_index': [],'TotalVolume': [],'KPI': []})
df3 = pd.DataFrame({'ItemGroup': [],'Item': [],'Location': [],'Item_location': [],'PO-index': [],'PO-Week': [],'PO-Year': [],'POs': [],'Volume': [],'Cost': [],'GapPercen': []})



for ind in df.index:
  if(df['ItemGroup'][ind] == 'Total Volume'):
    new_row = pd.DataFrame({'ItemGroup': [df['ItemGroup'][ind-1]], 'PO_index': [df['PO-index'][ind-1]], 'TotalVolume': [df['Item'][ind]], 'KPI': [df['Location'][ind]]})
    df2 = pd.concat([df2, new_row], ignore_index = True)
  else:
    new_row = pd.DataFrame({'ItemGroup': [df['ItemGroup'][ind]],'Item': [df['Item'][ind]],'Location': [df['Location'][ind]],'Item_location': [df['Item_location'][ind]],'PO-index': [df['PO-index'][ind]],'PO-Week':[df['PO-Week'][ind]],'PO-Year':[df['PO-Year'][ind]],'POs': [df['POs'][ind]],'Volume': [df['Volume'][ind]],'Cost': [df['Cost'][ind]],'GapPercen': [df['GapPercen'][ind]]})
    df3 = pd.concat([df3, new_row], ignore_index = True)

#df2['TotalVolume']=df2['TotalVolume'].round().astype(int)
#df2 = df2['KPI'].round(decimals = 4)

grouped = df2.groupby("ItemGroup").agg({"KPI": ["mean", "max"]})
grouped.columns = ['_'.join(col) for col in grouped.columns.values]
concat_list = []
for i, row in grouped.iterrows():
    mean = grouped.loc[i]['KPI_mean'].astype(str)
    max = grouped.loc[i]['KPI_max'].astype(str)
    value = i + ' (mean = ' + mean + ', max = ' + max  +')'
    concat_list.append(value)
concat_list = np.array(concat_list)

app = dash.Dash(__name__)

app.layout = html.Div([

    html.Button('PUBLISH', id='publish', n_clicks=0,
                style={'position': 'absolute',
                       'right': '10px',
                       'z-index': '1',
                       'top': '10px',
                       'font-size': '20px',
                       'padding': '10px 10px',
                       'fontWeight': 'bold'}
                ),

    dcc.Dropdown(
        id='itemgroup-dropdown',
        options=[{'label': i, 'value': i} for i in concat_list],
        placeholder="Select a Itemgroup",
        style = {'margin-top' : '50px'}
    ),

    dash_table.DataTable(
    id='total-volume-table',
    columns=[{'name': 'PO_index', 'id': 'PO_index'},
             {'name': 'TotalVolume', 'id': 'TotalVolume', 'type' : 'numeric', 'format' : Format(scheme=Scheme.fixed, precision=2)},
             {'name': 'KPI', 'id': 'KPI', 'type' : 'numeric', 'format' : Format(scheme=Scheme.fixed, precision=2)}
            ],
    row_deletable=True,
    selected_rows=[],
    page_action='native',
    page_current=0,
    page_size=50,
    style_table={
            'width': '40%',
        },
    style_cell={
            'padding': '5px',
            'textAlign': 'center',
            'overflow': 'hidden',
            'textOverflow': 'ellipsis',
            'maxWidth': 0,
            'width':'33%'
        },
    style_header={
            'fontWeight': 'bold',
            'fontsize' : '50px',
            'textAlign': 'center',
        },
    ),

    dcc.Store(id='intermediate-value'),

    dcc.Dropdown(
        id='choice-dropdown',
        options=[{'label': 'volume', 'value': 'volume'},{'label': 'KPI', 'value': 'KPI'}],
        placeholder="Select a Volume/KPI"
    ),

    html.Hr(),

    dcc.Dropdown(
        id='data-dropdown',
        placeholder="Select a value"
    ),

    dash_table.DataTable(
    id='specific-table',
    columns=[{'name': 'ItemGroup', 'id': 'ItemGroup', 'editable': False},
             {'name': 'Item', 'id': 'Item', 'editable': False},
             {'name': 'Location', 'id': 'Location', 'editable': False},
             {'name': 'Item_location', 'id': 'Item_location', 'editable': False},
             {'name': 'PO-index', 'id': 'PO-index', 'editable': False},
             {'name': 'PO-Week', 'id': 'PO-Week', 'editable': False},
             {'name': 'PO-Year', 'id': 'PO-Year', 'editable': False},
             {'name': 'POs', 'id': 'POs', 'editable': True},
             {'name': 'Volume', 'id': 'Volume', 'editable': False},
             {'name': 'Cost', 'id': 'Cost', 'editable': False},
             {'name': 'GapPercen', 'id': 'GapPercen', 'editable': False}
            ],
    page_action='native',
    page_current=0,
    page_size=50,
    style_table={
            'width': '100%',
        },
    style_cell={
            'padding': '5px',
            'textAlign': 'center',
            'overflow': 'hidden',
            'textOverflow': 'ellipsis',
            'maxWidth': 0,
    },
    style_header={
            'fontWeight': 'bold',
            'textAlign': 'center',
    },
    ),

    html.Div(id='total-volume-output'),

    dcc.Store(id='intermediate-value2'),
])

@app.callback(
    Output('total-volume-table', 'data'),
    Input('itemgroup-dropdown', 'value'))
def update_total_volume_table(selected_itemgroup):
    selected_itemgroup = str(selected_itemgroup.split(" (")[0])
    filtered_df2 = df2[df2['ItemGroup'] == selected_itemgroup]
    return filtered_df2.to_dict('records')

@app.callback(
    Output('intermediate-value', 'data'),
    Input('total-volume-table', 'data_timestamp'),
    State('total-volume-table', 'data'),
    State('total-volume-table', 'data_previous'),
    Input('intermediate-value', 'data'))
def show_removed_rows(time,current, previous,df_deleted):
    if df_deleted is None:
        df_deleted = []
    if previous is None:
        dash.exceptions.PreventUpdate()
    else:
        for row in previous:
            if row not in current:
                df_deleted.append(row)
    return df_deleted


@app.callback(
    Output('publish', 'n_clicks'),
    Input('publish', 'n_clicks'),
    Input('intermediate-value', 'data'),
    Input('intermediate-value2', 'data'))
def show_removed_rows(n_clicks,df_deleted,df_edited):
    if (n_clicks > 0):
        df_deleted = pd.DataFrame(df_deleted)
        with open('removed_data.csv', 'w') as f:
            df_deleted.to_csv(f, header=False)
        df_edited = pd.DataFrame(df_edited)
        with open('edited_data.csv', 'w') as f:
            df_edited.to_csv(f, header=False)
    return 0

@app.callback(
    Output('data-dropdown', 'options'),
    Input('choice-dropdown','value'),
    Input('total-volume-table', 'data'))
def set_dat_options(selected_choice,data):
    filtered_df2 = pd.DataFrame.from_dict(data)
    concat_list = []
    if selected_choice == 'volume':
        for i, row in filtered_df2.iterrows():
            volume = filtered_df2.loc[i]['TotalVolume'].astype(str)
            po_index = filtered_df2.loc[i]['PO_index'].astype(str)
            value = volume + ' (PO_' + po_index + ') '
            concat_list.append(value)
        concat_list = np.array(concat_list)
        a = [{'label': i, 'value': i} for i in concat_list]
    elif selected_choice == 'KPI':
        for i, row in filtered_df2.iterrows():
            volume = filtered_df2.loc[i]['KPI'].astype(str)
            po_index = filtered_df2.loc[i]['PO_index'].astype(str)
            value = volume + ' (PO_' + po_index + ') '
            concat_list.append(value)
        concat_list = np.array(concat_list)
        a = [{'label': i, 'value': i} for i in concat_list]
    return a


@app.callback(
    Output('specific-table', 'data'),
    Input('data-dropdown', 'value'),
    Input('choice-dropdown', 'value'),
    Input('itemgroup-dropdown', 'value'))
def update_specific_table(selected_value,selected_choice,selected_itemgroup):
    selected_value = float(selected_value.split(" (")[0])
    selected_itemgroup = str(selected_itemgroup.split(" (")[0])
    if selected_choice == 'volume':
        filtered_df2 = df2[df2['TotalVolume'] == selected_value]
    elif selected_choice == 'KPI':
        filtered_df2 = df2[df2['KPI'] == selected_value]
    container = filtered_df2.iloc[0]['PO_index']
    filtered_df3 = df3[(df3['PO-index'] == container) & (df3['ItemGroup'] == selected_itemgroup)]
    #table_rows = [html.Tr([html.Td(row['ItemGroup']), html.Td(row['Item']), html.Td(row['Location']), html.Td(row['Item_location']), html.Td(row['PO-index']), html.Td(row['PO-Week']), html.Td(row['PO-Year']), html.Td(row['POs']), html.Td(row['Volume']), html.Td(row['Cost']), html.Td(row['GapPercen'])]) for idx, row in filtered_df3.iterrows()]
    return filtered_df3.to_dict('records')


@app.callback(
    Output('total-volume-output', 'children'),
    Input('specific-table', 'data'))
def display_total_volume(table_data):
    total_volume = sum(int(row['POs']) * row['Volume'] for row in table_data)
    return f'Total Volume: {total_volume}'


@app.callback(
    Output('intermediate-value2', 'data'),
    Input('specific-table', 'data_timestamp'),
    Input('specific-table', 'data'),
    Input('intermediate-value2', 'data'),
    State('specific-table', 'data_previous'))
def save_edited_rows(time_stamp, data, df_edited, data_previous):
    if df_edited is None:
        df_edited = []
    current_data = pd.DataFrame(data)
    previous_data = pd.DataFrame(data_previous)
    diff_poss = current_data['POs'] != previous_data['POs']
    edited_data = current_data[diff_poss].T.to_dict()
    df_edited.append(edited_data)
    return df_edited

if __name__ == '__main__':
    app.run_server(debug=True)