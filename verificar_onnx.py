
import numpy as np
import pandas as pd
import onnxruntime as ort

# 1. Cargar modelo ONNX
sesion = ort.InferenceSession("modelos/iris.onnx")

# 2. Obtener nombre de entrada
nombre_entrada = sesion.get_inputs()[0].name

# 3. Cargar datos de prueba
df = pd.read_csv("datos/iris_test.csv")

columnas = [
    "sepal length (cm)",
    "sepal width (cm)",
    "petal length (cm)",
    "petal width (cm)"
]

# 4. Tomar una flor para probar
entrada = df[columnas].iloc[0].values.astype(np.float32)
entrada = entrada.reshape(1, 4)

# 5. Realizar predicción
resultados = sesion.run(
    None,
    {nombre_entrada: entrada}
)

prediccion = int(resultados[0][0])
real = int(df["target"].iloc[0])

clases = ["Iris Setosa", "Iris Versicolor", "Iris Virginica"]

print("Predicción:", clases[prediccion])
print("Clase real:", clases[real])
print("¿Predicción correcta?:", prediccion == real)
