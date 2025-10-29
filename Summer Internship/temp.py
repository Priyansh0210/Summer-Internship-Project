import sqlite3 as sql

con = sql.connect('database.db')
 
records = con.execute('''
    SELECT * FROM grades
''')

for r in records:
    print(r)

con.close()
