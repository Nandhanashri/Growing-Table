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
    html.Br(),
    dash_table.DataTable(
        id='summary2-table',
        columns=[
            {'name': 'PO-index', 'id': 'PO-index'},
            {'name': 'Wos-mean', 'id': 'Wos-mean'},
            {'name': 'Wos-max', 'id': 'Wos-max'},
            {'name': 'Wos-min', 'id': 'Wos-min'}
        ],
        filter_action='native',
        style_cell={'textAlign': 'center', 'fontSize': 14, 'font-family': 'Helvetica'},
        style_header={'backgroundColor': 'lightgrey', 'fontWeight': 'bold'},
        page_size=20
    ),
    html.Br(),
    dash_table.DataTable(
        id='details-table',
        columns=[
            {'name': 'ItemGroup', 'id': 'ItemGroup'},
            {'name': 'Item', 'id': 'Item'},
            {'name': 'Location', 'id': 'Location'},
            {'name': 'Item_location', 'id': 'Item_location'},
            {'name': 'Article Desc', 'id': 'Article Desc'},
            {'name': 'Vendor Id', 'id': 'Vendor Id'},
            {'name': 'Vendor Name', 'id': 'Vendor Name'},
            {'name': 'PO-index', 'id': 'PO-index'},
            {'name': 'PO-Week-Date', 'id': 'PO-Week-Date'},
            {'name': 'PO-Week', 'id': 'PO-Week'},
            {'name': 'PO-Year', 'id': 'PO-Year'},
            {'name': 'POs', 'id': 'POs'},
            {'name': 'Volume', 'id': 'Volume'},
            {'name': 'Cost', 'id': 'Cost'},
            {'name': 'GapPercen', 'id': 'GapPercen'},
            {'name': 'TotInv', 'id': ' TotInv'},
            {'name': 'Demand', 'id': 'Demand'},
            {'name': 'Wos', 'id': 'Wos'},
        ],
        data=[],
        filter_action='native',
        style_cell={'textAlign': 'center', 'fontSize': 14, 'font-family': 'Helvetica'},
        style_header={'backgroundColor': 'lightgrey', 'fontWeight': 'bold'},
        page_size=20
    )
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
        return summary_df.to_dict('records')

# add callback function for the summary table
@app.callback(
    Output('summary2-table', 'data'),
    Input('summary-table', 'active_cell'),
    State('summary-table', 'data')
)
def update_details_table(active_cell, summary_table_data):
    if active_cell is not None:
        selected_item_group = summary_table_data[active_cell['row_id']]['ItemGroup']
        Date = summary_table_data[active_cell['row_id']]['PO-Week-Date']
        Location = summary_table_data[active_cell['row_id']]['Location']
        filtered_df = df[(df['ItemGroup'] == selected_item_group) & (df['PO-Week-Date'] == Date) & (df['Location'] == Location)]
        summary_df = filtered_df.groupby(['PO-index']).agg({'Wos': ['mean', 'max', 'min']}).reset_index()
        summary_df.columns = summary_df.columns.droplevel(0)
        summary_df.columns = ['PO-index','Wos-mean', 'Wos-max', 'Wos-min']
        summary_df = summary_df.reset_index().rename(columns={"index": "id"})
        summary_df = summary_df.to_dict('records')
        return summary_df
    else:
        return []


# add callback function for the summary table
@app.callback(
    Output('details-table', 'data'),
    Input('summary-table', 'active_cell'),
    Input('summary2-table', 'active_cell'),
    State('summary-table', 'data'),
    State('summary2-table', 'data')
)
def update_details_table(active_cell1, active_cell2, summary_table_data1, summary_table_data2):
    if (active_cell1 is not None) & (active_cell2 is  not None):
        selected_item_group = summary_table_data1[active_cell1['row_id']]['ItemGroup']
        Date = summary_table_data1[active_cell1['row_id']]['PO-Week-Date']
        Location = summary_table_data1[active_cell1['row_id']]['Location']
        PO_index = summary_table_data2[active_cell2['row_id']]['PO-index']
        details_data = df[(df['ItemGroup'] == selected_item_group) & (df['PO-Week-Date'] == Date) & (df['Location'] == Location) & (df['PO-index'] == PO_index)].to_dict('records')
        return details_data
    else:
        return []

if __name__ == '__main__':
    app.run_server(debug=True)

#Changes to be made
# Make POs editable --> store edited ones in csv when publish button is triggered
# Delete option for table 2 --> store deleted in csv when publish button is triggered
# Decimal points
# tab for each table
# Total Volume for 3rd table (Sum of prod(pos n vol)
# Save changes of edited and deleted rows in actual data
# After save changes is triggered atleast , the app closes