import pandas as pd
import dash
from dash import dcc
from dash import html
from dash.dependencies import Input, Output, State
from dash import dash_table
import numpy as np
from dash.dash_table.Format import Format, Scheme
import csv

with open("published_data.csv", 'w') as file:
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


#
#
# df2[['TotalVolume', 'KPI']] = df2[['TotalVolume', 'KPI']].applymap("{:.2f}".format)
# df2.to_csv('filename.csv', index=False)

#df2 = df2.applymap(lambda x: '{:.2f}'.format(x) if isinstance(x, (int, float)) else x)

#
# TotalVolume = df.select_dtypes(include=['float', 'int']).columns
# df2[TotalVolume] = df2[TotalVolume].applymap(lambda x: '{:.2f}'.format(x) if isinstance(x, (int, float)) else x)
# print(df2)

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

    html.Button('PUBLISH', id='publish', n_clicks=0),
    # html.Button('PUBLISH', id='publish', n_clicks=0,
    #             style={'font-size': '24px', 'border': '2px solid red',
    #                    'position': 'absolute', 'top': '10px', 'right': '10px'}),


    dcc.Dropdown(
        id='itemgroup-dropdown',
        options=[{'label': i, 'value': i} for i in concat_list],
        placeholder="Select a Itemgroup"
    ),

    html.Button('SELECT ALL', id='select_all', n_clicks=0),

    dash_table.DataTable(
    id='total-volume-table',
    columns=[{'name': 'PO_index', 'id': 'PO_index'},
             {'name': 'TotalVolume', 'id': 'TotalVolume', 'type' : 'numeric', 'format' : Format(scheme=Scheme.fixed, precision=2)},
             {'name': 'KPI', 'id': 'KPI', 'type' : 'numeric', 'format' : Format(scheme=Scheme.fixed, precision=2)}
            ],
    row_selectable='multi',
    row_deletable=False,
    selected_rows=[],
    page_action='native',
    page_current=0,
    page_size=50,
    ),

    html.Div(id='hidden-div', style={'display': 'none'}),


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
    columns=[{'name': 'ItemGroup', 'id': 'ItemGroup'},
             {'name': 'Item', 'id': 'Item'},
             {'name': 'Location', 'id': 'Location'},
             {'name': 'Item_location', 'id': 'Item_location'},
             {'name': 'PO-index', 'id': 'PO-index'},
             {'name': 'PO-Week', 'id': 'PO-Week'},
             {'name': 'PO-Year', 'id': 'PO-Year'},
             {'name': 'POs', 'id': 'POs'},
             {'name': 'Volume', 'id': 'Volume'},
             {'name': 'Cost', 'id': 'Cost'},
             {'name': 'GapPercen', 'id': 'GapPercen'}
            ],
    page_action='native',
    page_current=0,
    page_size=50,
    )
])

@app.callback(
    Output('total-volume-table', 'data'),
    Input('itemgroup-dropdown', 'value')
)
def update_total_volume_table(selected_itemgroup):
    selected_itemgroup = str(selected_itemgroup.split(" (")[0])
    filtered_df2 = df2[df2['ItemGroup'] == selected_itemgroup]
    return filtered_df2.to_dict('records')

@app.callback(
    Output('total-volume-table', 'selected_rows'),
    [Input('select_all', 'n_clicks')],
    [State('total-volume-table', 'derived_virtual_data'),
     State('total-volume-table', 'selected_rows')])
def select_all(n_clicks, rows, selected_rows):
    if n_clicks > 0:
        if rows is not None:
            return list(range(len(rows)))
        else:
            return []
    else:
        return selected_rows


@app.callback(
    [dash.dependencies.Output('hidden-div', 'style'),
     dash.dependencies.Output('publish', 'n_clicks')],
    [dash.dependencies.Input('publish', 'n_clicks'),
    dash.dependencies.Input('total-volume-table', 'data'),
    dash.dependencies.Input('total-volume-table', 'selected_rows')]
)
def print_value(n_clicks,data,selected_rows):
    if(n_clicks > 0):
        data_dashtable = pd.DataFrame(data)
        data_dashtable1 = pd.DataFrame()
        for i in selected_rows:
            selection = data_dashtable.iloc[i]
            data_dashtable1 = data_dashtable1.append(selection, ignore_index=True)
        with open('published_data.csv', 'a') as f:
            data_dashtable1.to_csv(f, header=False)


    style = {'display': 'none'}
    return style, 0

@app.callback(
    Output('data-dropdown', 'options'),
    Input('choice-dropdown','value'),
    Input('itemgroup-dropdown', 'value')
)
def set_dat_options(selected_choice,selected_itemgroup):
    selected_itemgroup = str(selected_itemgroup.split(" (")[0])
    filtered_df2 = df2[df2['ItemGroup'] == selected_itemgroup]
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
    Input('itemgroup-dropdown', 'value')
)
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


if __name__ == '__main__':
    app.run_server(debug=True)


# Make PO column editable
# 1st table styles and spaces improvement needed