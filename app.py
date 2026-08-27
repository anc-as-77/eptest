from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Endpoint activo en Vast.ai"}

@app.get("/predict")
def predict():
    return {"result": "Procesamiento completado"}
