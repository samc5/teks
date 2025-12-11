# import dotenv and load
import dotenv
dotenv.load_dotenv()

from openai import OpenAI
import os
import csv
import tempfile
import io

client = OpenAI(api_key = os.getenv("OPENAI_API_KEY"))

VECTOR_STORE_ID = os.getenv("VECTOR_STORE_ID")

# Create only if doesn't exist
if VECTOR_STORE_ID:
    vector_store = client.vector_stores.retrieve(VECTOR_STORE_ID)
    print(f"Using existing vector store: {vector_store.id}")
else:
    vector_store = client.vector_stores.create(
        name="teks",
        description="Vector store for TEKS test documents",
        expires_after={'anchor': 'last_active_at', 'days': 7}, 
    )
    print(f"Created new vector store: {vector_store.id}")
    print("Add this to your .env: VECTOR_STORE_ID=" + vector_store.id)

# Delete all files in vector store
existing_files = client.vector_stores.files.list(vector_store_id=vector_store.id)
for f in existing_files.data:
    print(f"Deleting existing file {f.id} from vector store...")
    client.vector_stores.files.delete(
        vector_store_id=vector_store.id,
        file_id=f.id
    )

# Read TSV and upload each row as a document
tsv_path = "../superbigone.tsv"
with open(tsv_path, "r", encoding="utf-8") as f:
    reader = csv.reader(f, delimiter="\t")
    
    for i, row in enumerate(reader):
        if len(row) < 4:
            continue
        if i % 100 != 0:
            continue # For testing, only upload every 100th row
        
        new_id = row[0].strip()
        statement = row[2].strip()
        grade = row[3].strip()
        
        if not new_id or not statement:
            continue
        
        # Create document content
        content = f"ID: {new_id}\nGrade: {grade}\n\n{statement}"
        filename = f"{new_id}.txt"
        
        # Upload as file-like object
        file_bytes = content.encode("utf-8")
        file_obj = io.BytesIO(file_bytes)
        file_obj.name = filename
        
        print(f"Uploading {filename}...")
        try:
            client.vector_stores.files.upload_and_poll(
                vector_store_id=vector_store.id,
                file=file_obj
            )
        except Exception as e:
            print(f"  Error uploading {filename}: {e}")
        print(f"statement is {statement}")

        # Progress indicator
        if (i + 1) % 100 == 0:
            print(f"  Processed {i + 1} rows...")

print("Upload complete!")


