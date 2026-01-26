import sqlite3

DB_NAME = 'documents.db'

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    # Create table with new schema
    conn.execute('''
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT DEFAULT 'E papërcaktuar',
            drive_file_id TEXT NOT NULL,
            web_view_link TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Migration: Check if category column exists, if not add it
    try:
        conn.execute('SELECT category FROM documents LIMIT 1')
    except sqlite3.OperationalError:
        conn.execute('ALTER TABLE documents ADD COLUMN category TEXT DEFAULT "E papërcaktuar"')
        
    conn.commit()
    conn.close()

def add_document(title, category, drive_file_id, web_view_link):
    conn = get_db_connection()
    conn.execute('INSERT INTO documents (title, category, drive_file_id, web_view_link) VALUES (?, ?, ?, ?)',
                 (title, category, drive_file_id, web_view_link))
    conn.commit()
    conn.close()

def get_documents(search_query=None, category_filter=None):
    conn = get_db_connection()
    query = 'SELECT * FROM documents WHERE 1=1'
    params = []

    if search_query:
        query += ' AND title LIKE ?'
        params.append(f'%{search_query}%')
    
    if category_filter and category_filter != 'Të gjitha':
        query += ' AND category = ?'
        params.append(category_filter)

    query += ' ORDER BY created_at DESC'
    
    doc_rows = conn.execute(query, params).fetchall()
    conn.close()
    
    documents = []
    for row in doc_rows:
        documents.append({
            'id': row['id'],
            'title': row['title'],
            'category': row['category'], # Include category in response
            'drive_file_id': row['drive_file_id'],
            'web_view_link': row['web_view_link'],
            'created_at': row['created_at']
        })
    return documents

def update_document(doc_id, title, category):
    conn = get_db_connection()
    conn.execute('UPDATE documents SET title = ?, category = ? WHERE id = ?',
                 (title, category, doc_id))
    conn.commit()
    conn.close()

def delete_document(doc_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM documents WHERE id = ?', (doc_id,))
    conn.commit()
    conn.close()
