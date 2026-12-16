from flask import Flask, request, render_template_string
from datetime import datetime

app = Flask(__name__)
visitas = []

PAGINA = """
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Reels de tu zona</title>
<style>
body {
  background:#10101a;
  color:white;
  font-family:Arial;
  text-align:center;
  padding:35px 20px;
}
h1 {font-size:30px;}
p {color:#bbb;line-height:1.6;}
button {
  background:#9147ff;
  color:white;
  border:0;
  padding:16px 25px;
  border-radius:12px;
  font-size:16px;
}
</style>
</head>
<body>
<h1>🎬 Los mejores reels de tu zona</h1>

<p>
Descubrí contenido popular cerca de vos.
Compartí voluntariamente tu ubicación para
encontrar reels de tu zona.
</p>

<button onclick="compartir()">
Compartir mi ubicación
</button>

<p id="estado"></p>

<script>
function compartir() {
  if (!navigator.geolocation) {
    document.getElementById("estado").textContent =
      "Ubicación no disponible.";
    return;
  }

  navigator.geolocation.getCurrentPosition(
    async function(pos) {
      await fetch("/ubicacion", {
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({
          lat:pos.coords.latitude,
          lon:pos.coords.longitude
        })
      });
      document.getElementById("estado").textContent =
        "¡Ubicación compartida!";
    },
    function() {
      document.getElementById("estado").textContent =
        "No compartiste tu ubicación.";
    }
  );
}
</script>
</body>
</html>
"""

@app.route("/")
def inicio():
    visitas.append({
        "fecha":datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        "navegador":request.user_agent.string[:200]
    })
    return render_template_string(PAGINA)

@app.route("/ubicacion", methods=["POST"])
def ubicacion():
    datos=request.get_json(silent=True) or {}
    if "lat" in datos and "lon" in datos:
        visitas.append({
            "fecha":datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "ubicacion_compartida":"Sí",
            "coordenadas":datos
        })
    return {"ok":True}

@app.route("/panel")
def panel():
    return "<h1>Panel de visitas</h1><pre>"+str(visitas)+"</pre>"

if __name__ == "__main__":
    app.run(host="0.0.0.0",port=5000)
