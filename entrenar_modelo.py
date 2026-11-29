
import os
import numpy as np
import pandas as pd

from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

from skl2onnx import convert_sklearn
from skl2onnx.common.data_types import FloatTensorType

# 1. Crear carpetas de resultados
os.makedirs("modelos", exist_ok=True)
os.makedirs("datos", exist_ok=True)

# 2. Cargar dataset Iris
iris = load_iris()

X = iris.data.astype(np.float32)
y = iris.target.astype(np.int64)

# 3. Dividir datos
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 4. Entrenar modelo
modelo = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

modelo.fit(X_train, y_train)

# 5. Evaluar modelo
predicciones = modelo.predict(X_test)
accuracy = accuracy_score(y_test, predicciones)

print("Accuracy:", accuracy)

# 6. Convertir modelo a ONNX
modelo_onnx = convert_sklearn(
    modelo,
    initial_types=[
        ("float_input", FloatTensorType([None, 4]))
    ],
    target_opset=12
)

with open("modelos/iris.onnx", "wb") as archivo:
    archivo.write(modelo_onnx.SerializeToString())

# 7. Guardar datos de prueba
columnas = iris.feature_names + ["target"]

df_test = pd.DataFrame(
    np.column_stack((X_test, y_test)),
    columns=columnas
)

df_test.to_csv(
    "datos/iris_test.csv",
    index=False
)

print("Modelo ONNX generado correctamente.")
print("Datos de prueba guardados correctamente.")
