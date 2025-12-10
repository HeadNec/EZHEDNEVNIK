import sqlite3

conn = sqlite3.connect("ezhednev.db")
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS EZHE (
id INTEGER PRIMATY KEY,
data TEXT NOT NULL,
name TEXT NOT NULL,
texxt TEXT NOT NULL)
''')

conn.commit()
conn.close()