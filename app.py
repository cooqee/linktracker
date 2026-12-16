from flask import Flask, request, render_template_string, Response
from datetime import datetime
from functools import wraps
import os

app = Flask(__name__)

visitas = []

CLAVE = os.environ.get("PANEL_PASSWORD")

PAGINA = """
<h1>🎬 Los mejores reels de tu zona</h1>
<p>Descubrí contenido popular cerca de vos.</p>
<p>Podés compartir voluntariamente tu ubicación
para encontrar contenido cercano.</p>
<button onclick="compartir()">Compartir ubicación</button>
<p id="estado"></p>

<script>
function compartir() {
  navigator.geolocation.getCurrentPosition(async p => {
    await fetch('/ubicacion', {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({
        lat:p.coords.latitude,
        lon:p.coords.longitude
      })
    });
    document.getElementById('estado').textContent =
      'Ubicación compartida correctamente.';
  }, () => {
    document.getElementById('estado').textContent =
      'No compartiste tu ubicación.';
  });
}
</script>
"""

def protegido(f):
    @wraps(f)
    def comprobar(*args, **kwargs):
        if not CLAVE or request.authorization is None:
            return Response(
                "Acceso no autorizado",
                401,
                {"WWW-Authenticate": 'Basic realm="Panel privado"'}
            )
        return f(*args, **kwargs)
    return comprobar

@app.route("/")
def inicio():
    visitas.append({
        "fecha": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "navegador": request.user_agent.string[:200]
    })
    return render_template_string(PAGINA)

@app.route("/ubicacion", methods=["POST"])
def ubicacion():
    datos = request.get_json(silent=True) or {}
    if "lat" in datos and "lon" in datos:
        visitas.append({
            "fecha": datetime.now().isoformat(),
            "ubicacion_autorizada": datos
        })
    return {"ok": True}

@app.route("/panel")
@protegido
def panel():
    return render_template_string("""
    <h1>Panel privado LinkTracker</h1>
    {% for v in visitas %}
      <hr><pre>{{ v }}</pre>
    {% endfor %}
    """, visitas=visitas)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
