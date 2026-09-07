import os
import time
import urllib.request
import urllib.error
import json

BACKEND_CALLBACK_URL = os.getenv("BACKEND_CALLBACK_URL")
AUTH_TOKEN_SECRET = os.getenv("AUTH_TOKEN_SECRET")
CONTAINER_ID = os.getenv("CONTAINER_ID", "unknown_instance")

def check_service(url: str, max_retries: int = 50, delay: int = 5) -> bool:
    """Verifica si un puerto/servicio responde localmente."""
    for attempt in range(1, max_retries + 1):
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=3) as response:
                if response.status in (200, 404):
                    return True
        except Exception:
            pass
        time.sleep(delay)
    return False

def get_last_log_lines(filepath: str, lines_count: int = 25) -> str:
    """Lee las últimas líneas de un archivo de log si existe."""
    if not os.path.exists(filepath):
        return f"El archivo de log {filepath} no existe."
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
            return "".join(lines[-lines_count:])
    except Exception as e:
        return f"Error al leer el log {filepath}: {str(e)}"

def send_callback(payload: dict):
    if not BACKEND_CALLBACK_URL:
        print("ERROR: BACKEND_CALLBACK_URL no está configurado.")
        return

    target_url = f"{BACKEND_CALLBACK_URL.rstrip('/')}/instance-status"
    data = json.dumps(payload).encode('utf-8')

    req = urllib.request.Request(
        target_url, 
        data=data, 
        headers={
            "Content-Type": "application/json",
            "X-Auth-Token": AUTH_TOKEN_SECRET or ""
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req) as resp:
            print(f"Notificación enviada con éxito. Respuesta: {resp.status}")
    except urllib.error.URLError as e:
        print(f"Error al enviar notificación a {target_url}: {e}")

def main():
    print("Iniciando verificación de servicios locales...")
    
    # 1. Comprobar ComfyUI (127.0.0.1:8188) - Damos 3 minutos (36 reintentos x 5s)
    comfy_ok = check_service("http://127.0.0.1:8188", max_retries=36, delay=5)
    
    # 2. Comprobar FastAPI interna (127.0.0.1:8000)
    api_ok = check_service("http://127.0.0.1:8000/", max_retries=12, delay=5)

    is_ready = comfy_ok and api_ok

    # Si ComfyUI falló, capturamos las últimas líneas de su log
    details_msg = "Todos los servicios iniciados correctamente."
    if not comfy_ok:
        log_summary = get_last_log_lines("/workspace/comfyui.log", lines_count=20)
        details_msg = f"ComfyUI falló o tardó demasiado en iniciar.\n--- ÚLTIMOS LOGS DE COMFYUI ---\n{log_summary}"

    report = {
        "instance_id": CONTAINER_ID,
        "status": "ready" if is_ready else "failed",
        "comfyui_status": "online" if comfy_ok else "offline",
        "api_status": "online" if api_ok else "offline",
        "details": details_msg
    }

    print(f"Resultado de verificación: {report}")
    send_callback(report)

if __name__ == "__main__":
    main()
