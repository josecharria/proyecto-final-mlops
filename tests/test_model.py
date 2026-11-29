
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score

from app.model import IrisModel


def test_model_prediction():
    """Verifica que el modelo genere una predicción válida."""

    model = IrisModel()

    features = [5.1, 3.5, 1.4, 0.2]

    prediction = model.predict(features)

    classes = [
        "Iris Setosa",
        "Iris Versicolor",
        "Iris Virginica"
    ]

    assert prediction in classes


def test_model_accuracy():
    """Verifica que la precisión del modelo sea al menos 0.80."""

    model = IrisModel()

    data = pd.read_csv("datos/iris_test.csv")

    X = data.drop(columns=["target"]).values
    y_real = data["target"].values

    predictions = []

    for features in X:
        prediction = model.predict(features)

        class_mapping = {
            "Iris Setosa": 0,
            "Iris Versicolor": 1,
            "Iris Virginica": 2
        }

        predictions.append(class_mapping[prediction])

    accuracy = accuracy_score(y_real, predictions)

    print(f"\nAccuracy del modelo: {accuracy:.2f}")

    assert accuracy >= 0.80
