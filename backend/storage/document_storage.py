# backend/storage/document_storage.py

import os
from abc import ABC, abstractmethod

class DocumentStorage(ABC):
    @abstractmethod
    async def upload_file(self, file_path: str, destination_blob_name: str) -> str:
        pass

    @abstractmethod
    async def download_file(self, blob_name: str, destination_path: str):
        pass

    @abstractmethod
    async def delete_file(self, blob_name: str):
        pass

class LocalDocumentStorage(DocumentStorage):
    def __init__(self, base_dir: str = "./local_storage"):
        self.base_dir = base_dir
        os.makedirs(base_dir, exist_ok=True)

    async def upload_file(self, file_path: str, destination_blob_name: str) -> str:
        dest_path = os.path.join(self.base_dir, destination_blob_name)
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        with open(file_path, "rb") as f_in:
            with open(dest_path, "wb") as f_out:
                f_out.write(f_in.read())
        return destination_blob_name

    async def download_file(self, blob_name: str, destination_path: str):
        src_path = os.path.join(self.base_dir, blob_name)
        if not os.path.exists(src_path):
            raise FileNotFoundError(f"File {blob_name} not found in local storage.")
        
        os.makedirs(os.path.dirname(destination_path), exist_ok=True)
        with open(src_path, "rb") as f_in:
            with open(destination_path, "wb") as f_out:
                f_out.write(f_in.read())

    async def delete_file(self, blob_name: str):
        file_to_delete = os.path.join(self.base_dir, blob_name)
        if os.path.exists(file_to_delete):
            os.remove(file_to_delete)
        else:
            print(f"Warning: File {blob_name} not found for deletion.")

# Example for cloud storage (e.g., S3) - conceptual, requires AWS SDK
# class S3DocumentStorage(DocumentStorage):
#     def __init__(self, bucket_name: str):
#         self.bucket_name = bucket_name
#         # self.s3_client = boto3.client('s3') # Requires boto3

#     async def upload_file(self, file_path: str, destination_blob_name: str) -> str:
#         # self.s3_client.upload_file(file_path, self.bucket_name, destination_blob_name)
#         print(f"Simulating S3 upload: {file_path} to s3://{self.bucket_name}/{destination_blob_name}")
#         return f"s3://{self.bucket_name}/{destination_blob_name}"

#     async def download_file(self, blob_name: str, destination_path: str):
#         # self.s3_client.download_file(self.bucket_name, blob_name, destination_path)
#         print(f"Simulating S3 download: s3://{self.bucket_name}/{blob_name} to {destination_path}")

#     async def delete_file(self, blob_name: str):
#         # self.s3_client.delete_object(Bucket=self.bucket_name, Key=blob_name)
#         print(f"Simulating S3 deletion: s3://{self.bucket_name}/{blob_name}")

if __name__ == "__main__":
    import asyncio

    async def main():
        local_storage = LocalDocumentStorage()
        
        # Create a dummy file
        dummy_file_path = "./test_doc.txt"
        with open(dummy_file_path, "w") as f:
            f.write("This is a test document.")

        # Upload file
        uploaded_path = await local_storage.upload_file(dummy_file_path, "documents/my_test_doc.txt")
        print(f"Uploaded to: {uploaded_path}")

        # Download file
        downloaded_path = "./downloaded_doc.txt"
        await local_storage.download_file("documents/my_test_doc.txt", downloaded_path)
        print(f"Downloaded to: {downloaded_path}")

        # Delete file
        await local_storage.delete_file("documents/my_test_doc.txt")
        print("File deleted.")

        # Clean up dummy file
        os.remove(dummy_file_path)
        os.remove(downloaded_path)
        os.rmdir("./local_storage/documents") # Clean up the created directory
        os.rmdir("./local_storage") # Clean up the base directory

    asyncio.run(main())
