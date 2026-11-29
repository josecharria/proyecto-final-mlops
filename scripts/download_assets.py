
import os
from azure.storage.blob import BlobServiceClient

def download_blob(container, blob_name, destination):
    connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")

    if not connection_string:
        raise ValueError("No se encontró la conexión con Azure")

    service = BlobServiceClient.from_connection_string(
        connection_string
    )

    blob = service.get_blob_client(
        container=container,
        blob=blob_name
    )

    os.makedirs(os.path.dirname(destination), exist_ok=True)

    with open(destination, "wb") as file:
        file.write(blob.download_blob().readall())

    print(f"Descargado correctamente: {container}/{blob_name}")


if __name__ == "__main__":
    download_blob(
        container="models",
        blob_name="iris.onnx",
        destination="modelos/iris.onnx"
    )

    download_blob(
        container="datasets",
        blob_name="iris_test.csv",
        destination="datos/iris_test.csv"
    )
