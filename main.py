import os
import pickle
from typing import List
from faiss import IndexFlatIP
import RAG
import httpx

indices = None


def update_db(new_db):
    db_path = RAG.abspath("db.pkl")

    with open(db_path, "wb") as f:
        pickle.dump(new_db, f)


db = []

db_path = RAG.abspath("db.pkl")
if os.path.exists(db_path):
    with open(db_path, "rb+") as f:
        db = pickle.load(f)

while True:
    print("""
    1. Ask Questions
    2. Upload Document
    3. Remove Document
    4. Exit""")
    try:
        choice: int = int(input("\nEnter your choice: "))
    except ValueError:
        print("\nInvalid choice !!")
        continue
    if choice == 1:
        if not db:
            print("\nNo documents available : Upload at least one file !!")
            continue

        for idx, doc in enumerate(db):
            print(f"{idx + 1}. {doc["title"]}")
        print("0. Exit")
        try:
            doc_index: int = int(input("\nChoose Document: ")) - 1
            if doc_index == -1:
                continue
            elif doc_index < 0 or doc_index >= len(db):
                print("\nInvalid index.")
                continue

            print(f"\nAnswering questions from {db[doc_index]['title']}...")
            while True:
                query: str = input("\nUser : ")
                if query.lower() in ["quit", "exit"]:
                    break
                response: str = RAG.query_response(query, db[doc_index]["index"], db[doc_index]["chunks"])
                print(f"\nBot: {response}")

        except TypeError:
            print("\nInvalid choice !!")


    elif choice == 2:
        filename: str = RAG.abspath(input("\nEnter the file path: ").strip('"'))
        if not os.path.exists(filename):
            print("\nFile doesn't exist...")
            continue

        try:
            index: IndexFlatIP
            chunks: List[str]

            index, chunks = RAG.process_document(filename)
            db.append({
                "title": filename,
                "index": index,
                "chunks": chunks
            })
            update_db(db)

        except ValueError:
            print("\nInvalid filename/filetype...")

        except httpx.ConnectError:
            print("\nConnection error...")


    elif choice == 3:
        if not db:
            print("\nNo documents available : Upload at least one file !!")
            continue

        for idx, doc in enumerate(db):
            print(f"{idx + 1}. {doc["title"]}")
        print("0. Exit")

        try:
            doc_index: int = int(input("\nEnter the index of the document you want to remove: ")) - 1
            if doc_index == -1:
                continue
            elif doc_index < 0 or doc_index >= len(db):
                print("\nInvalid index.")
                continue
            db.pop(doc_index)
            update_db(db)
            print("\nDocument removed successfully.")

        except ValueError:
            print("\nInvalid choice !!")

    elif choice == 4:
        quit("\nExiting...")

    else:
        print("\nInvalid choice.")