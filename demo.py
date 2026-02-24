import sqlite3

conn = sqlite3.connect('demo.db')
c = conn.cursor()

#c.execute('Create table users (id integer primary key, name text, email text, password text, sucursal_id integer)')


c.execute('select * from users')
print(c.fetchall())