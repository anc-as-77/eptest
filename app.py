import os
import html
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

app = FastAPI(title="File Explorer")

@app.get("/", response_class=HTMLResponse)
@app.get("/{full_path:path}", response_class=HTMLResponse)
def browse_files(full_path: str = ""):
    target_path = os.path.abspath(os.path.join("/", full_path))

    if not os.path.exists(target_path):
        raise HTTPException(status_code=404, detail="Ruta no encontrada")

    if os.path.isfile(target_path):
        try:
            with open(target_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read(5000)  # Lee los primeros 5000 caracteres
            escaped_content = html.escape(content)
            return f"""
            <html>
                <body style="font-family: monospace; padding: 20px;">
                    <a href="javascript:history.back()">&larr; Volver</a>
                    <h2>Archivo: {target_path}</h2>
                    <pre style="background: #f4f4f4; padding: 15px; border-radius: 5px;">{escaped_content}</pre>
                </body>
            </html>
            """
        except Exception as e:
            return f"Error al leer archivo: {str(e)}"

    # Si es un directorio, listar archivos y carpetas
    try:
        items = sorted(os.listdir(target_path))
    except PermissionError:
        raise HTTPException(status_code=403, detail="Permiso denegado")

    parent_path = os.path.dirname(target_path)
    parent_link = f'<li><a href="/{parent_path.lstrip("/")}">📁 .. (Subir)</a></li>' if target_path != "/" else ""

    links = []
    for item in items:
        item_full_path = os.path.join(target_path, item).lstrip("/")
        abs_item_path = os.path.join(target_path, item)
        is_dir = os.path.isdir(abs_item_path)
        icon = "📁" if is_dir else "📄"
        links.append(f'<li>{icon} <a href="/{item_full_path}">{item}</a></li>')

    items_html = "\n".join(links)

    return f"""
    <html>
        <head><title>Explorador de Archivos</title></head>
        <body style="font-family: Arial, sans-serif; padding: 20px;">
            <h2>Ruta actual: {target_path}</h2>
            <ul style="line-height: 1.8; list-style-type: none; padding-left: 0;">
                {parent_link}
                {items_html}
            </ul>
        </body>
    </html>
    """
