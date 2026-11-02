import pymysql as DB

connection = DB.connect(host='localhost',user='root',password='252003',port=3306,database='genai')

get_Query = "select * from users inner join ChatMessages on users.UserID = ChatMessages.UserID;"

cursor = connection.cursor()
cursor.execute(get_Query)
Data = cursor.fetchall()

connection.close()

print(Data)

# connection = DB.connect(host='localhost',user='root',password='252003',port=3306,database='genai')

# Insert_Query = '''
# INSERT INTO ChatMessages (UserID, MessageText, MessageType) 
# VALUES (%s, %s, %s)'''
# DataToInsert =[(1, 'What is the difference between WHERE and HAVING?', 'User'),
# (1, 'WHERE filters rows before grouping, while HAVING filters groups after aggregation.', 'Bot'),
# (2, 'Can you give me an SQL query example?', 'User'),
# (2, 'SELECT * FROM users WHERE UserID = 1;', 'Bot'),
# (3, 'How can I automate Excel tasks?', 'User'),
# (3, 'You can use Power Automate Desktop or VBA for Excel automation.', 'Bot'),
# (4, 'What is an API?', 'User'),
# (4, 'An API is a set of rules that allows applications to communicate with each other.', 'Bot'),
# (5, 'Thank you!', 'User'),
# (5, 'You are welcome. Have a great day!', 'Bot')]
# cursor = connection.cursor()
# cursor.executemany(Insert_Query,DataToInsert)
# connection.commit()

# connection.close()

