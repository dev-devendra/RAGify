# cli/main.py

import argparse
import asyncio
import httpx # For making HTTP requests to the backend API

# Assuming the backend API is running at this URL
BACKEND_API_URL = "http://localhost:8000"

async def ingest_command(file_path: str):
    print(f"Ingesting file: {file_path}")
    async with httpx.AsyncClient() as client:
        try:
            with open(file_path, "rb") as f:
                files = {"file": (os.path.basename(file_path), f, "application/octet-stream")}
                response = await client.post(f"{BACKEND_API_URL}/ingest", files=files)
                response.raise_for_status() # Raise an exception for HTTP errors
                print("Ingestion successful!")
                print(response.json())
        except httpx.HTTPStatusError as e:
            print(f"Error during ingestion: {e.response.status_code} - {e.response.text}")
        except FileNotFoundError:
            print(f"Error: File not found at {file_path}")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")

async def query_command(query_text: str):
    print(f"Querying: {query_text}")
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(f"{BACKEND_API_URL}/query", json={"query": query_text})
            response.raise_for_status()
            print("Query successful!")
            print(response.json())
        except httpx.HTTPStatusError as e:
            print(f"Error during query: {e.response.status_code} - {e.response.text}")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")

def main():
    parser = argparse.ArgumentParser(description="RAGify CLI for document ingestion and querying.")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Ingest command
    ingest_parser = subparsers.add_parser("ingest", help="Ingest a document")
    ingest_parser.add_argument("file_path", type=str, help="Path to the document file")

    # Query command
    query_parser = subparsers.add_parser("query", help="Query the RAGify system")
    query_parser.add_argument("query_text", type=str, help="The query string")

    args = parser.parse_args()

    if args.command == "ingest":
        asyncio.run(ingest_command(args.file_path))
    elif args.command == "query":
        asyncio.run(query_command(args.query_text))
    else:
        parser.print_help()

if __name__ == "__main__":
    import os # Required for os.path.basename in ingest_command
    main()
