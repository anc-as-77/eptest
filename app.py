from fastapi import FastAPI, Header, HTTPException, status
import os

app = FastAPI()

AUTH_TOKEN_SECRET = os.getenv("AUTH_TOKEN_SECRET")

def verify_token(x_auth_token: str):
    if AUTH_TOKEN_SECRET and x_auth_token != AUTH_TOKEN_SECRET:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Token inválido"
        )

@app.get("/")
def read_root(x_auth_token: str = Header(None)):
    verify_token(x_auth_token)
    return {"status": "ok", "message": "Endpoint activo en Vast.ai"}

@app.get("/logs/comfyui")
def read_comfyui_logs(x_auth_token: str = Header(None), lines: int = 50):
    verify_token(x_auth_token)
    log_path = "/workspace/comfyui.log"
    if not os.path.exists(log_path):
        return {"status": "error", "message": "Archivo comfyui.log no encontrado."}
    
    with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.readlines()
    
    return {"status": "ok", "logs": content[-lines:]}

@app.get("/logs/server")
def read_server_logs(x_auth_token: str = Header(None), lines: int = 50):
    verify_token(x_auth_token)
    log_path = "/workspace/server.log"
    if not os.path.exists(log_path):
        return {"status": "error", "message": "Archivo server.log no encontrado."}
    
    with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.readlines()
    
    return {"status": "ok", "logs": content[-lines:]}
