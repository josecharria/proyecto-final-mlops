
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.model import IrisModel
from app.storage import save_prediction

app = FastAPI(
    title="Iris Classification API",
    description="API para clasificar flores Iris utilizando ONNX",
    version="1.0"
)

# Cargar modelo
model = IrisModel()


class Flower(BaseModel):

    sepal_length: float = Field(gt=0)
    sepal_width: float = Field(gt=0)
    petal_length: float = Field(gt=0)
    petal_width: float = Field(gt=0)


@app.get("/")
def home():
    return {
        "message": "API de clasificación Iris funcionando"
    }


@app.post("/predict")
def predict(flower: Flower):

    features = [
        flower.sepal_length,
        flower.sepal_width,
        flower.petal_length,
        flower.petal_width
    ]

    try:
        prediction = model.predict(features)

        save_prediction(features, prediction)

        return {
            "prediction": prediction,
            "features": features
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
