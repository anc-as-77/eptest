import os
import time
import urllib.request
import urllib.error
import json

BACKEND_CALLBACK_URL = os.getenv("BACKEND_CALLBACK_URL")
AUTH_TOKEN_SECRET = os.getenv("AUTH_TOKEN_SECRET")
CONTAINER_ID = os.getenv("CONTAINER_ID", "unknown_instance")

def check_service(url: str, max_retries: int = 30, delay: int = 5) -> bool:
    """Verifica si un puerto/servicio responde localmente con reintentos."""
    for attempt in range(1, max_retries + 1):
        try:
            req = urllib.request.Request(url)
            with urllib.request.urlopen(req, timeout=3) as response:
                if response.status in (200, 404):  # Si responde HTTP está vivo
                    return True
        except Exception:
            pass
        time.sleep(delay)
    return False

def send_callback(payload: dict):
    """Envía la notificación POST al backend en Colab."""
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
    
    # 1. Comprobar ComfyUI (127.0.0.1:8188)
    comfy_ok = check_service("http://127.0.0.1:8188", max_retries=24, delay=5)
    
    # 2. Comprobar FastAPI interna (127.0.0.1:8000)
    api_ok = check_service("http://127.0.0.1:8000/", max_retries=12, delay=5)

    is_ready = comfy_ok and api_ok

    report = {
        "instance_id": CONTAINER_ID,
        "status": "ready" if is_ready else "failed",
        "comfyui_status": "online" if comfy_ok else "offline",
        "api_status": "online" if api_ok else "offline",
        "details": "Todos los servicios iniciados correctamente." if is_ready else "Falló la inicialización de uno o más servicios."
    }

    print(f"Resultado de verificación: {report}")
    send_callback(report)

if __name__ == "__main__":
    main()
