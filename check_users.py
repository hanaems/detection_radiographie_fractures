import psycopg2

conn = psycopg2.connect('postgresql://postgres:postgres@localhost/fracture_detection')
cur = conn.cursor()
cur.execute('SELECT id, email, first_name, last_name, role FROM users')

print('=== COMPTES UTILISATEURS ===')
for row in cur.fetchall():
    print(f'ID: {row[0]} | Email: {row[1]} | Nom: {row[2]} {row[3]} | Role: {row[4]}')

conn.close()
