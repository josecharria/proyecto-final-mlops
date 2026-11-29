
import os
from datetime import datetime, timezone

from azure.storage.blob import BlobServiceClient
from azure.core.exceptions import ResourceExistsError


def save_prediction(features, prediction):

    connection_string = os.getenv(
        "AZURE_STORAGE_CONNECTION_STRING"
    )

    if not connection_string:
        print("Azure no configurado. Predicción no registrada.")
        return

    environment = os.getenv("ENVIRONMENT", "dev").lower()

    if environment not in ["dev", "prod"]:
        raise ValueError("Entorno inválido")

    filename = f"predicciones_{environment}.txt"

    service = BlobServiceClient.from_connection_string(
        connection_string
    )

    blob = service.get_blob_client(
        container="predictions",
        blob=filename
    )

    # Crear archivo únicamente si todavía no existe
    if not blob.exists():
        blob.create_append_blob()

    timestamp = datetime.now(timezone.utc).isoformat()

    line = (
        f"{timestamp} | "
        f"Entrada: {features} | "
        f"Predicción: {prediction}\n"
    )

    blob.append_block(line.encode("utf-8"))
    print(f"Predicción registrada en Azure: {filename} - {timestamp}")
