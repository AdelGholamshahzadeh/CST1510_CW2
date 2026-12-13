import sqlite3

conn = sqlite3.connect("university.db")
cursor = conn.cursor()
cursor.execute("""CREATE TABLE IF NOT EXISTS student(
    id INTEGER PRIMARY KEY,
    name TEXT,
    course TEXT,
    mark INTEGER
)""")

conn.commit()

cursor.execute("""INSERT INTO student (name, course, mark)
VALUES (?,?,?)""",
("Ali", "CST1510", 79))

cursor.execute("""INSERT INTO student (name, course, mark)
VALUES (?,?,?)""",
("Engl", "CST1234", 99))

#tedious way ^

#less tedious way v

student = [("sara", "CST1212", 90), ("sam", "CST1001",  54)]

cursor.executemany("""
INSERT INTO student (name, course, mark)
VALUES(?, ?, ?)""", student)

conn.commit()

cursor.execute("SELECT * FROM student")

records = cursor.fetchall()

for record in records:
    print(record)