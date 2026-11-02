import pyodbc

conn = pyodbc.connect(
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=qa-sql.cvqpfjppolna.us-east-1.rds.amazonaws.com;"
    "DATABASE=master;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)

get_Query = 'Select top 10 * from VohraReporting.[dbo].MLICommercialAppealPhase2 WITH (NOLOCK)'
cursor = conn.cursor()
cursor.execute(get_Query)
Data = cursor.fetchall()

conn.close()

print(Data)