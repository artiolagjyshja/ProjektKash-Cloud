import os
import sqlite3
from flask import Flask, render_template, request, jsonify, redirect, url_for, send_from_directory
from werkzeug.utils import secure_filename
from database import init_db, add_document, get_documents, delete_document, get_db_connection
from drive_service import upload_to_drive, delete_from_drive

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max upload

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/uploads/<filename>')
def download_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/api/documents', methods=['GET'])
def list_documents():
    query = request.args.get('q')
    category = request.args.get('category')
    docs = get_documents(query, category)
    return jsonify(docs)

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    category = request.form.get('category', 'E papërcaktuar') # Get category from form data
    
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if file:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        try:
            # Try to integrate Drive Upload
            try:
                drive_file_id, web_link = upload_to_drive(filepath, filename)
                # Clean up local file after successful upload to Drive
                if os.path.exists(filepath):
                    os.remove(filepath)
            except Exception as drive_error:
                # If Drive upload fails, store locally
                print(f"Drive upload failed: {drive_error}. Using local storage instead.")
                drive_file_id = f"local_{filename}"
                web_link = f"/uploads/{filename}"
            
            add_document(filename, category, drive_file_id, web_link)
            return jsonify({'message': 'File uploaded successfully', 'link': web_link})
        except Exception as e:
            return jsonify({'error': str(e)}), 500

@app.route('/api/documents/<int:doc_id>', methods=['PUT'])
def update_doc(doc_id):
    data = request.json
    try:
        from database import update_document
        update_document(doc_id, data['title'], data['category'])
        return jsonify({'message': 'Document updated successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/documents/<int:doc_id>', methods=['DELETE'])
def delete_doc(doc_id):
    # Retrieve the doc from DB to get drive_file_id
    conn = get_db_connection() # Helper to get connection manually since get_documents returns list
    row = conn.execute('SELECT drive_file_id FROM documents WHERE id = ?', (doc_id,)).fetchone()
    conn.close()

    if row:
        drive_id = row['drive_file_id']
        try:
            delete_from_drive(drive_id)
        except Exception as e:
            print(f"Failed to delete from Drive: {e}")
    
    delete_document(doc_id)
    return jsonify({'message': 'Document deleted'})

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
