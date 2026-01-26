import requests
import sys

BASE_URL = 'http://127.0.0.1:5000/api'

def list_documents(query=None, category=None):
    params = {}
    if query: params['q'] = query
    if category: params['category'] = category
    
    try:
        response = requests.get(f"{BASE_URL}/documents", params=params)
        response.raise_for_status()
        docs = response.json()
        print(f"\n--- Lista e Dokumenteve ({len(docs)}) ---")
        for doc in docs:
            print(f"[{doc['id']}] {doc['title']} ({doc.get('category', 'Pa kategori')}) - {doc['web_view_link']}")
    except Exception as e:
        print(f"Gabim gjatë marrjes së dokumenteve: {e}")

def upload_document(filepath, category="Tjetër"):
    files = {'file': open(filepath, 'rb')}
    data = {'category': category}
    try:
        print(f"\nDuke ngarkuar {filepath}...")
        response = requests.post(f"{BASE_URL}/upload", files=files, data=data)
        print("Përgjigja:", response.json())
    except Exception as e:
        print(f"Gabim gjatë ngarkimit: {e}")

if __name__ == "__main__":
    print("=== Klienti Testues për ProjektKash ===")
    
    while True:
        print("\nZgjidhni veprimin:")
        print("1. Listo të gjitha dokumentet")
        print("2. Kërko dokumente")
        print("3. Dalje")
        # Note: Uploading via CLI requires a file path, keeping it simple for now
        
        choice = input("Zgjedhja: ")
        
        if choice == '1':
            list_documents()
        elif choice == '2':
            q = input("Kërko titull (Enter për bosh): ")
            cat = input("Kategoria (Enter për bosh): ")
            list_documents(q, cat)
        elif choice == '3':
            break
        else:
            print("Zgjedhje e pavlefshme.")
