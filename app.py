
from flask import Flask, request, render_template_string, Response
from datetime import datetime
from functools import wraps
import os

app = Flask(__name__)

visitas = []
CLAVE = os.environ.get("PANEL_PASSWORD")

PAGINA = """
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">

<title>Reels de tu zona</title>

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    min-height: 100vh;
    display: flex;
    justify-content: center;
    align-items: center;
    padding: 25px;

    font-family: Arial, sans-serif;
    color: white;

    background:
    linear-gradient(125deg,
    #405de6 0%,
    #833ab4 25%,
    #c13584 48%,
    #fd1d1d 72%,
    #fcb045 100%);
}

.tarjeta {
    width: 100%;
    max-width: 390px;
    min-height: 570px;
    padding: 40px 25px;

    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;

    background: rgba(255,255,255,0.16);
    border: 1px solid rgba(255,255,255,0.35);
    border-radius: 32px;

    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);

    box-shadow: 0 15px 45px rgba(0,0,0,0.2);
}

.logo {
    width: 85px;
    height: 85px;
    border-radius: 25px;

    display: flex;
    justify-content: center;
    align-items: center;

    background: rgba(255,255,255,0.22);
    border: 1px solid rgba(255,255,255,0.5);

    font-size: 48px;
    margin-bottom: 28px;
}

h1 {
    font-size: 34px;
    line-height: 1.15;
    font-weight: 800;
    margin: 0 0 22px;
}

.descripcion {
    font-size: 17px;
    line-height: 1.6;
    margin-bottom: 15px;
}

.secundario {
    font-size: 15px;
    line-height: 1.6;
    opacity: 0.9;
    margin-bottom: 30px;
}

button {
    width: 100%;
    max-width: 290px;
    padding: 17px 20px;

    border: none;
    border-radius: 50px;

    background: white;
    color: #171717;

    font-size: 16px;
    font-weight: bold;

    cursor: pointer;
    box-shadow: 0 8px 20px rgba(0,0,0,0.18);
}

button:active {
    transform: scale(0.97);
}

#estado {
    font-size: 13px;
    margin-top: 18px;
}
</style>
</head>

<body>

<div class="tarjeta">

    <div class="logo">🎬</div>

    <h1>🎬 Los mejores<br>reels de tu zona</h1>

    <p class="descripcion">
        Descubrí contenido popular cerca de vos.
    </p>

    <p class="secundario">
        Podés compartir voluntariamente tu ubicación
        para encontrar contenido cercano.
        El sitio solo registra si autorizaste compartirla;
        no guarda tus coordenadas.
    </p>

    <button onclick="compartir()">
        ⌖ Compartir ubicación
    </button>

    <p id="estado"></p>

</div>

<script>
async function compartir() {
    const estado = document.getElementById('estado');

    if (!navigator.geolocation) {
        estado.textContent = 'Tu navegador no admite ubicación.';
        return;
    }

    navigator.geolocation.getCurrentPosition(async (p) => {
        try {
            const respuesta = await fetch('/ubicacion', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    autorizada: true,
                    lat: p.coords.latitude,
                    lon: p.coords.longitude
                })
            });

            if (!respuesta.ok) throw new Error();

            estado.textContent = '¡Ubicación compartida correctamente!';
        } catch (e) {
            estado.textContent = 'No se pudo registrar.';
        }
    }, () => {
        estado.textContent = 'No compartiste tu ubicación.';
    });
}
</script>

</body>
</html>
"""


def protegido(f):
    @wraps(f)
    def comprobar(*args, **kwargs):
        auth = request.authorization

        if (not CLAVE or not auth
                or auth.password != CLAVE):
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
        "fecha": datetime.now().isoformat(),
        "ubicacion_autorizada": False
    })
    return render_template_string(PAGINA)


@app.route("/ubicacion", methods=["POST"])
def ubicacion():
    datos = request.get_json(silent=True) or {}

    if datos.get("autorizada") is not True:
        return {"ok": False}, 400

    lat = datos.get("lat")
    lon = datos.get("lon")

    if not isinstance(lat, (int, float)):
        return {"ok": False}, 400

    if not isinstance(lon, (int, float)):
        return {"ok": False}, 400

    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return {"ok": False}, 400

    visitas.append({
        "fecha": datetime.now().isoformat(),
        "evento": "Ubicación compartida voluntariamente",
        "latitud": lat,
        "longitud": lon
    })

    return {"ok": True}


@app.route("/panel")
@protegido
def panel():
    return render_template_string("""
    <h1>Panel privado LinkTracker</h1>
    <h3>Registros: {{ visitas|length }}</h3>
    {% for v in visitas %}
        <hr>
        <pre>{{ v }}</pre>
    {% endfor %}
    """, visitas=visitas)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

