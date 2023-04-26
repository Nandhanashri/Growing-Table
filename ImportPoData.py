import pandas as pd
import pyodbc
import datetime

def ImportAttrMain(conn, cursor):
    # Import CSV
    data = pd.read_csv('AttributeMaintenance.csv')
    data['LeadTime'] = data['LeadTime'].fillna(0)

    data['Vendor'] = data['Vendor'].astype(int)
    data['Vendor'] = data['Vendor'].astype(str)

    # data['Vendor'] = data['Vendor'].astype(str)
    data['LeadTime'] = data['LeadTime'].fillna(0)
    data['Re_Buyer'] = data['Re_Buyer'].fillna('None')
    data['Port_of_Origin'] = data['Port_of_Origin'].fillna('None')
    data['Active_Article'] = data['Active_Article'].fillna('None')
    data['Family_Code'] = data['Family_Code'].fillna('None')

    df = pd.DataFrame(data)

    # Insert DataFrame to Table
    for row in df.itertuples():
        print(row)

        # print(row.New_Item_Indicator)
        cursor.execute('''
                    INSERT INTO dbo.Attribute_Maintenance (Vendor,Family_Code,ItemName,ItemDesc,Ship_To,Active_Article,LeadTime,Weekly_Safety_Time,Re_Buyer,Port_of_Origin,New_Item_Indicator)
                    VALUES (?,?,?,?,?,?,?,?,?,?,'E')
                    ''',
                       row.Vendor,
                       row.Family_Code,
                       row.ItemName,
                       row.ItemDesc,
                       row.Ship_To,
                       row.Active_Article,
                       row.LeadTime,
                       row.Weekly_Safety_Time,
                       row.Re_Buyer,
                       row.Port_of_Origin
                       )
    conn.commit()

    cursor.execute('SELECT * FROM dbo.Attribute_Maintenance')

    for row in cursor:
        print('row = %r' % (row,))

def ImportPOSummaryOut(conn, cursor):
    # Import CSV
    data = pd.read_csv('PO_Data_Summary_Out_Master.csv') # sep = '|'
    df = pd.DataFrame(data)

    now = datetime.datetime.now()
    formatted_date = now.strftime('%Y-%m-%d %H:%M:%S')

    # Insert DataFrame to Table
    for row in df.itertuples():
        print(row)

        # print(row.New_Item_Indicator)
        cursor.execute('''
                    INSERT INTO dbo.Po_data_summary_out (RunDate,Planner,ItemGroup,Family_Code,Item,Loc,Article_Desc,Vendor_Id,Vendor_Name,PO_index,PO_Week_Date,PO_Week,PO_Year,POs,
                    Volume,Wos,Global_Index,PO_Volume)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                    ''',
                       formatted_date,
                       row.ItemGroup,
                       row.Planner,
                       row.Family_Code,
                       row.Item,
                       row.Location,
                       row.Article_Desc,
                       row.Vendor_Id,
                       row.Vendor_Name,
                       row.PO_index,
                       row.PO_Week_Date,
                       row.PO_Week,
                       row.PO_Year,
                       row.POs,
                       row.Volume,
                       row.Wos,
                       row.GlobalIndex,
                       row.POVolume
        )
    conn.commit()

def ImportDataUpload(conn, cursor):
    # Import CSV
    data = pd.read_csv('Data_Upload.csv') # sep = '|'
    df = pd.DataFrame(data)

    now = datetime.datetime.now()
    formatted_date = now.strftime('%Y-%m-%d %H:%M:%S')

    # Insert DataFrame to Table
    for row in df.itertuples():
        print(row)

        # print(row.New_Item_Indicator)
        cursor.execute('''
                    INSERT INTO dbo.Po_data_summary_out (RunDate,Planner,ItemGroup,Family_Code,Item,Loc,Article_Desc,Vendor_Id,Vendor_Name,PO_index,PO_Week_Date,PO_Week,PO_Year,POs,
                    Volume,Wos,Global_Index,PO_Volume)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                    ''',
                       row.RunDate,
                       row.Planner,
                       row.ItemGroup,
                       row.Family_Code,
                       row.Item,
                       row.Loc,
                       row.Article_Desc,
                       row.Vendor_Id,
                       row.Vendor_Name,
                       row.PO_index,
                       row.PO_Week_Date,
                       row.PO_Week,
                       row.PO_Year,
                       row.POs,
                       row.Volume,
                       row.Wos,
                       row.Global_Index,
                       row.PO_Volume
        )
    conn.commit()

if __name__ == '__main__':
    conn = pyodbc.connect('Driver={SQL Server};'
                          'Server=ENG0000003235;'
                          'Database=Bobs;'
                          'Trusted_Connection=yes;')
    cursor = conn.cursor()

    ImportDataUpload(conn, cursor)
    # ImportPOSummaryOut(conn, cursor)