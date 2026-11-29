
import os
import numpy as np
import onnxruntime as ort

class IrisModel:

    def __init__(self):
        model_path = os.getenv(
            "MODEL_PATH",
            "modelos/iris.onnx"
        )

        self.session = ort.InferenceSession(model_path)
        self.input_name = self.session.get_inputs()[0].name

        self.classes = [
            "Iris Setosa",
            "Iris Versicolor",
            "Iris Virginica"
        ]

    def predict(self, features):

        entrada = np.array(
            features,
            dtype=np.float32
        ).reshape(1, 4)

        resultado = self.session.run(
            None,
            {self.input_name: entrada}
        )

        prediction = int(resultado[0][0])

        return self.classes[prediction]
