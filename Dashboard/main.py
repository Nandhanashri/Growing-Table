import pandas as pd
import dash
from dash import dcc
from dash import html
from dash.dependencies import Input, Output
from dash import dash_table
import numpy as np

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

app = dash.Dash(__name__)

app.layout = html.Div([
    dcc.Dropdown(
        id='itemgroup-dropdown',
        options=[{'label': i, 'value': i} for i in df2['ItemGroup'].unique()],
        placeholder="Select a Itemgroup"
    ),

    dash_table.DataTable(
    id='total-volume-table',
    columns=[{'name': 'PO_index', 'id': 'PO_index'},
             {'name': 'TotalVolume', 'id': 'TotalVolume'},
             {'name': 'KPI', 'id': 'KPI'}
            ],


    row_selectable='multi',
    row_deletable=False,
    selected_rows=[],
    page_action='native',
    page_current=0,
    page_size=50,
    ),

    # html.Table([
    #     html.Thead(html.Tr([ html.Th('PO_index'), html.Th('TotalVolume'), html.Th('KPI')])),
    #     html.Tbody(id='total-volume-table')
    # ]),
    #
    # html.Hr(),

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

    # html.Table([
    #     html.Thead(html.Tr([html.Th('ItemGroup'), html.Th('Item'), html.Th('Location'), html.Th('Item_location'), html.Th('PO-index'), html.Th('PO-Week'), html.Th('PO-Year'), html.Th('POs'), html.Th('Volume'), html.Th('Cost'), html.Th('GapPercen')])),
    #     html.Tbody(id='specific-table')
    # ])

])

@app.callback(
    Output('total-volume-table', 'data'),
    Input('itemgroup-dropdown', 'value')
)
def update_total_volume_table(itemgroup):
    filtered_df2 = df2[df2['ItemGroup'] == itemgroup]
    #table_rows = [html.Tr([ html.Td(row['PO_index']), html.Td(row['TotalVolume']), html.Td(row['KPI'])]) for idx, row in filtered_df2.iterrows()]
    return filtered_df2.to_dict('records')

@app.callback(
    Output('data-dropdown', 'options'),
    Input('choice-dropdown','value'),
    Input('itemgroup-dropdown', 'value')
)
def set_dat_options(selected_choice,selected_itemgroup):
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
