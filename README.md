# Sistema MLOps para clasificación de flores Iris

## 1. Descripción del proyecto

Este proyecto implementa un sistema de despliegue automatizado de modelos de Machine Learning mediante prácticas MLOps y un pipeline de integración y entrega continua (CI/CD).

La solución utiliza un modelo de clasificación de flores Iris en formato ONNX, una aplicación desarrollada con FastAPI y una interfaz web que permite realizar predicciones a partir de las características de una flor.

El objetivo principal es automatizar las pruebas, construcción y despliegue de la aplicación en dos ambientes independientes: desarrollo (`dev`) y producción (`prod`).

## 2. Arquitectura de la solución

La solución integra los siguientes servicios y tecnologías:

| Componente | Tecnología | Función |
|---|---|---|
| Repositorio | GitHub | Almacenar el código fuente y administrar las ramas |
| Automatización | GitHub Actions | Ejecutar el pipeline CI/CD |
| Modelo | ONNX Runtime | Cargar y ejecutar el modelo de clasificación |
| Aplicación | FastAPI | Exponer el servicio de predicción |
| Interfaz web | HTML, CSS y JavaScript | Permitir la interacción con el modelo |
| Contenedorización | Docker | Empaquetar la aplicación y el modelo |
| Registro de imágenes | GitHub Container Registry (GHCR) | Almacenar las imágenes Docker |
| Almacenamiento | Azure Blob Storage | Alojar el modelo, los datos de prueba y los registros |
| Despliegue | Azure Container Apps | Ejecutar los servicios en la nube |

### Flujo general

1. Se realiza un cambio en el código y se envía mediante `push` a la rama `dev` o `prod`.
2. GitHub Actions inicia automáticamente el pipeline correspondiente.
3. La etapa de pruebas descarga el modelo ONNX y los datos de prueba desde Azure Blob Storage.
4. Se ejecutan las pruebas unitarias para verificar el funcionamiento del modelo.
5. Si las pruebas son exitosas, se construye la imagen Docker con el modelo descargado.
6. La imagen se publica en GitHub Container Registry.
7. Se actualiza automáticamente la aplicación correspondiente en Azure Container Apps.

## 3. Organización del repositorio

La estructura principal del proyecto es la siguiente:

```text
proyecto-final-mlops/
│
├── .github/
│   └── workflows/
│       └── pipeline.yml
│
├── app/
│   ├── main.py
│   ├── model.py
│   └── storage.py
│
├── scripts/
│   └── download_assets.py
│
├── tests/
│   └── test_model.py
│
├── Dockerfile
├── requirements.txt
├── .gitignore
└── README.md
```

**Nota:** El modelo ONNX y el conjunto de datos de prueba no se almacenan en el repositorio. Estos archivos se descargan desde Azure Blob Storage durante la ejecución del pipeline.

## 4. Modelo y datos

Se utiliza un modelo de clasificación de flores Iris en formato ONNX.

El modelo recibe cuatro características numéricas:

- Longitud del sépalo.
- Ancho del sépalo.
- Longitud del pétalo.
- Ancho del pétalo.

El resultado corresponde a una de las siguientes clases:

- Iris Setosa.
- Iris Versicolor.
- Iris Virginica.

Los archivos se encuentran alojados en Azure Blob Storage:

| Contenedor | Archivo | Descripción |
|---|---|---|
| `models` | `iris.onnx` | Modelo de clasificación |
| `datasets` | `iris_test.csv` | Datos utilizados para las pruebas |
| `predictions` | `predicciones_dev.txt` | Registro de predicciones del ambiente de desarrollo |
| `predictions` | `predicciones_prod.txt` | Registro de predicciones del ambiente de producción |

## 5. Pipeline CI/CD

El pipeline se encuentra definido en:

`.github/workflows/pipeline.yml`

Se ejecuta automáticamente cuando se realiza un `push` a cualquiera de las ramas `dev` o `prod`. También permite su ejecución manual.

El pipeline está organizado en tres trabajos:

### 5.1. Test

- Descarga el código del repositorio.
- Configura Python.
- Instala las dependencias.
- Descarga el modelo ONNX y los datos de prueba desde Azure Blob Storage.
- Ejecuta las pruebas unitarias mediante Pytest.

Se contemplan dos verificaciones principales:

1. Comprobar que el modelo realiza correctamente una predicción con datos de entrada definidos.
2. Verificar que la exactitud del modelo no sea inferior al umbral establecido de 0.80.

Si las pruebas fallan, los siguientes trabajos no se ejecutan.

### 5.2. Build

Una vez superadas las pruebas:

- Descarga el código fuente.
- Obtiene el modelo ONNX desde Azure Blob Storage.
- Construye la imagen Docker utilizando el Dockerfile.
- Publica la imagen en GitHub Container Registry (GHCR).

La imagen se etiqueta de acuerdo con la rama que ejecuta el pipeline:

- `dev`
- `prod`

### 5.3. Deploy

Finalmente, GitHub Actions se autentica en Azure y actualiza la aplicación correspondiente en Azure Container Apps.

| Rama | Aplicación | Imagen |
|---|---|---|
| `dev` | `iris-dev` | `ghcr.io/josecharria/proyecto-final-mlops:dev` |
| `prod` | `iris-prod` | `ghcr.io/josecharria/proyecto-final-mlops:prod` |

De esta manera, cada rama tiene su propio endpoint y ambiente de ejecución.

## 6. Aplicación e interfaz de predicción

La aplicación utiliza FastAPI para exponer el servicio de clasificación.

Además, cuenta con una interfaz web desarrollada con HTML, CSS y JavaScript que permite al usuario:

1. Ingresar las cuatro características de la flor.
2. Enviar los datos al servicio de predicción.
3. Obtener la especie identificada por el modelo.

La aplicación dispone de los siguientes endpoints:

| Endpoint | Método | Función |
|---|---|---|
| `/` | GET | Presenta la interfaz web |
| `/predict` | POST | Recibe las características y devuelve la predicción |
| `/docs` | GET | Permite consultar la documentación interactiva de FastAPI |

### Ejemplo de solicitud

```json
{
  "sepal_length": 5.1,
  "sepal_width": 3.5,
  "petal_length": 1.4,
  "petal_width": 0.2
}
```

La respuesta incluye la clase predicha y las características recibidas.

## 7. Registro de predicciones

Cada solicitud realizada al endpoint `/predict` genera un registro en Azure Blob Storage.

Los registros se almacenan en archivos TXT independientes según el ambiente de ejecución.

Cada línea contiene:

- Fecha y hora de la predicción.
- Características recibidas.
- Resultado de la clasificación.

Esta separación permite conservar un historial de las predicciones realizadas en desarrollo y producción para futuros procesos de monitoreo y análisis.

## 8. Configuración y seguridad

Las credenciales de acceso a Azure y demás datos sensibles se administran mediante secretos de GitHub Actions.

Los principales secretos utilizados son:

- `AZURE_STORAGE_CONNECTION_STRING`: permite acceder a los recursos de Azure Blob Storage.
- `AZURE_CREDENTIALS`: permite la autenticación de GitHub Actions en Azure para realizar los despliegues.

Las credenciales no se almacenan directamente en el repositorio.

## 9. Actualización de modelos

El modelo ONNX se mantiene en Azure Blob Storage y no se versiona directamente en GitHub.

Para desplegar una nueva versión del modelo se debe:

1. Obtener o entrenar el nuevo modelo en formato ONNX.
2. Actualizar el archivo `iris.onnx` en el contenedor `models` de Azure Blob Storage.
3. Realizar un `push` a la rama correspondiente (`dev` o `prod`).
4. El pipeline descargará el modelo disponible, ejecutará las pruebas y construirá una nueva imagen Docker.
5. Si las pruebas son exitosas, la aplicación correspondiente se actualizará automáticamente en Azure Container Apps.

El sistema permite automatizar el proceso de incorporación y despliegue de nuevas versiones de modelos existentes.

**Nota:** Actualmente, los ambientes `dev` y `prod` consumen el mismo archivo de modelo almacenado en Azure Blob Storage. La separación de los ambientes se realiza en el despliegue y en el registro de predicciones.

## 10. Ejecución local

Para ejecutar el proyecto localmente se requiere Python 3.11 y acceso al modelo ONNX.

### Crear entorno virtual

```bash
python -m venv venv
```

### Activar el entorno virtual en Windows

```powershell
.\venv\Scripts\Activate.ps1
```

### Instalar dependencias

```bash
pip install -r requirements.txt
```

### Configurar la conexión con Azure

En PowerShell, configurar la variable de entorno:

```powershell
$env:AZURE_STORAGE_CONNECTION_STRING = "CADENA_DE_CONEXION"
```

### Ejecutar la aplicación

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

La interfaz estará disponible en:

`http://127.0.0.1:8000`

La documentación interactiva de FastAPI estará disponible en:

`http://127.0.0.1:8000/docs`

Para ejecutar las pruebas:

```bash
python -m pytest tests/ -v
```

## 11. Conclusión

El proyecto implementa una solución MLOps que integra almacenamiento externo de modelos y datos, pruebas automatizadas, construcción de contenedores y despliegue continuo en la nube.

La separación de los ambientes de desarrollo y producción permite gestionar de forma independiente las versiones desplegadas de la aplicación, mientras que el almacenamiento de predicciones proporciona información para futuros procesos de monitoreo.

La solución demuestra cómo automatizar el ciclo de despliegue de aplicaciones basadas en modelos de Machine Learning mediante GitHub Actions, Docker y servicios de Microsoft Azure.
