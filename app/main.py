

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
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


@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Clasificador de flores Iris</title>

        <style>
            * {
                box-sizing: border-box;
            }

            body {
                font-family: Arial, sans-serif;
                background: #f1f5f9;
                margin: 0;
                padding: 30px 15px;
                color: #1e293b;
            }

            .container {
                max-width: 600px;
                margin: 30px auto;
                background: white;
                padding: 30px;
                border-radius: 14px;
                box-shadow: 0 5px 20px rgba(0,0,0,0.08);
            }

            h1 {
                text-align: center;
                color: #2563eb;
                margin-bottom: 10px;
            }

            .description {
                text-align: center;
                color: #64748b;
                margin-bottom: 30px;
            }

            .field {
                margin-bottom: 18px;
            }

            label {
                display: block;
                font-weight: bold;
                margin-bottom: 7px;
            }

            input {
                width: 100%;
                padding: 12px;
                border: 1px solid #cbd5e1;
                border-radius: 8px;
                font-size: 16px;
            }

            input:focus {
                outline: none;
                border-color: #2563eb;
            }

            button {
                width: 100%;
                padding: 14px;
                background: #2563eb;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
                cursor: pointer;
                margin-top: 10px;
            }

            button:hover {
                background: #1d4ed8;
            }

            button:disabled {
                background: #94a3b8;
                cursor: not-allowed;
            }

            #resultado {
                display: none;
                margin-top: 25px;
                padding: 18px;
                border-radius: 8px;
                text-align: center;
                background: #eff6ff;
                border: 1px solid #bfdbfe;
            }

            #resultado h2 {
                color: #1d4ed8;
                margin-bottom: 8px;
            }

            #mensaje {
                color: #64748b;
                text-align: center;
                margin-top: 15px;
            }

            .docs {
                text-align: center;
                margin-top: 25px;
            }

            .docs a {
                color: #2563eb;
                text-decoration: none;
            }
        </style>
    </head>

    <body>
        <div class="container">

            <h1>Clasificador de flores Iris CD/CI</h1>

            <p class="description">
                Ingresa las medidas de la flor para identificar su especie
                mediante un modelo de inteligencia artificial.
            </p>

            <form id="formulario">

                <div class="field">
                    <label for="sepal_length">
                        Longitud del sépalo (cm)
                    </label>
                    <input type="number" id="sepal_length"
                        step="any" min="0.01" required>
                </div>

                <div class="field">
                    <label for="sepal_width">
                        Ancho del sépalo (cm)
                    </label>
                    <input type="number" id="sepal_width"
                        step="any" min="0.01" required>
                </div>

                <div class="field">
                    <label for="petal_length">
                        Longitud del pétalo (cm)
                    </label>
                    <input type="number" id="petal_length"
                        step="any" min="0.01" required>
                </div>

                <div class="field">
                    <label for="petal_width">
                        Ancho del pétalo (cm)
                    </label>
                    <input type="number" id="petal_width"
                        step="any" min="0.01" required>
                </div>

                <button type="submit" id="boton">
                    Predecir especie
                </button>

            </form>

            <div id="resultado">
                <h2>Resultado de la predicción</h2>
                <p id="especie"></p>
            </div>

            <p id="mensaje"></p>

            <div class="docs">
                <a href="/docs" target="_blank">
                    Consultar documentación de la API
                </a>
            </div>

        </div>

        <script>
            const formulario = document.getElementById("formulario");
            const boton = document.getElementById("boton");
            const mensaje = document.getElementById("mensaje");
            const resultado = document.getElementById("resultado");
            const especie = document.getElementById("especie");

            formulario.addEventListener("submit", async function(event) {
                event.preventDefault();

                resultado.style.display = "none";
                mensaje.textContent = "Realizando predicción...";
                boton.disabled = true;

                const datos = {
                    sepal_length: Number(document.getElementById("sepal_length").value),
                    sepal_width: Number(document.getElementById("sepal_width").value),
                    petal_length: Number(document.getElementById("petal_length").value),
                    petal_width: Number(document.getElementById("petal_width").value)
                };

                try {
                    const respuesta = await fetch("/predict", {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify(datos)
                    });

                    const informacion = await respuesta.json();

                    if (!respuesta.ok) {
                        throw new Error(
                            informacion.detail || "No fue posible realizar la predicción."
                        );
                    }

                    especie.textContent = informacion.prediction;
                    resultado.style.display = "block";
                    mensaje.textContent = "Predicción realizada correctamente.";

                } catch (error) {
                    mensaje.textContent = "Error: " + error.message;

                } finally {
                    boton.disabled = false;
                }
            });
        </script>

    </body>
    </html>
    """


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
