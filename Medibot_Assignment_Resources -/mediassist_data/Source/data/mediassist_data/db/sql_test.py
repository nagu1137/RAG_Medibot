import sqlite3

conn = sqlite3.connect("mediassist.db")
cursor = conn.cursor()

# List tables
cursor.execute("""
SELECT name
FROM sqlite_master
WHERE type='table'
""")

tables = cursor.fetchall()

print("TABLES:")
for table in tables:
    print(table[0])

print("\n" + "="*50)

for table in tables:
    table_name = table[0]

    print(f"\nTABLE: {table_name}")

    cursor.execute(
        f"PRAGMA table_info({table_name})"
    )

    columns = cursor.fetchall()

    for col in columns:
        print(col)

    print("\nSample Rows:")

    cursor.execute(
        f"SELECT * FROM {table_name} LIMIT 5"
    )

    rows = cursor.fetchall()

    for row in rows:
        print(row)

    print("\n" + "="*50)

conn.close()