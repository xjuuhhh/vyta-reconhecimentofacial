"""
Servidor da demonstração Vyta.

Recebe o quadro capturado pela câmera do navegador, compara com as fotos
cadastradas na pasta img/ usando DeepFace e SÓ devolve os dados fictícios
se o rosto for de alguém cadastrado.

Como rodar:
    pip install -r requirements.txt
    python app.py
    abrir http://localhost:5000
"""
import base64
import os
import tempfile
from datetime import datetime

from deepface import DeepFace
from flask import Flask, jsonify, request, send_from_directory

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__, static_folder=BASE_DIR, static_url_path="")

# ---------------------------------------------------------------------------
# "Banco de dados" da demonstração: foto cadastrada -> dados FICTÍCIOS.
# Para cadastrar mais alguém: coloque a foto em img/ e adicione uma linha aqui.
# Use fotos frontais, bem iluminadas e com um único rosto.
# ---------------------------------------------------------------------------
PACIENTES = [
    {
        "foto": "img/img5.jpg",
        "nome": "Julia Costa",
        "cpf": "111.111.111-11",
        "id": "PAC-101",
        "medico": "Dr. Roberto Almeida (CRM 45892)",
        "convenio": "Unimed Nacional",
    },
    {
        "foto": "img/img9.jpg",
        "nome": "Carlos Eduardo Souza",
        "cpf": "222.222.222-22",
        "id": "PAC-202",
        "medico": "Dra. Juliana Mendes (CRM 78410)",
        "convenio": "Bradesco Saúde",
    },
    {
        "foto": "img/img6.jpg",     # <-- O arquivo novo que você colocou
        "nome": "Matheus Siqueira",  # <-- Insira o nome real ou fictício
        "cpf": "333.333.333-33",     # <-- Insira o CPF fictício
        "id": "PAC-303",             # <-- ID do paciente
        "medico": "Dr. Riquelme Macedo (CRM 00000)",
        "convenio": "Unimed Nacional",
    },
    {
        "foto": "img/img8.jpg",
        "nome": "Luisa Delgado",
        "cpf": "444.444.444-44",
        "id": "PAC-404",
        "medico": "Dra. Beatriz Santos (CRM 12345)",
        "convenio": "Amil Saúde",
    },
    {
        "foto": "img/img4.jpg",
        "nome": "Renato Costa",
        "cpf": "555.555.555-55",
        "id": "PAC-505",
        "medico": "Dr. Fernando Rocha (CRM 67890)",
        "convenio": "SulAmérica",
    },
]

MODELO = "Facenet512"
METRICA = "cosine"


@app.route("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/reconhecer", methods=["POST"])
def reconhecer():
    dados = request.get_json(silent=True) or {}
    imagem_b64 = dados.get("imagem", "")

    if "," in imagem_b64:  # remove o prefixo "data:image/jpeg;base64,"
        imagem_b64 = imagem_b64.split(",", 1)[1]

    try:
        bytes_img = base64.b64decode(imagem_b64)
    except Exception:
        return jsonify({"status": "erro", "mensagem": "Imagem inválida."}), 400

    # DeepFace aceita caminho de arquivo, então salvamos o quadro temporariamente
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
        tmp.write(bytes_img)
        caminho_captura = tmp.name

    try:
        melhor = None  # (distancia, paciente)

        for paciente in PACIENTES:
            caminho_foto = os.path.join(BASE_DIR, paciente["foto"])
            resultado = DeepFace.verify(
                img1_path=caminho_foto,
                img2_path=caminho_captura,
                model_name=MODELO,
                distance_metric=METRICA,
                enforce_detection=True,
            )
            if resultado["verified"]:
                if melhor is None or resultado["distance"] < melhor[0]:
                    melhor = (resultado["distance"], paciente)

        if melhor is None:
            # Ninguém cadastrado bateu: NENHUM dado é enviado ao navegador
            return jsonify({"status": "negado"})

        distancia, paciente = melhor
        return jsonify(
            {
                "status": "liberado",
                "distancia": round(distancia, 4),
                "paciente": {
                    "nome": paciente["nome"],
                    "cpf": paciente["cpf"],
                    "id": paciente["id"],
                    "medico": paciente["medico"],
                    "convenio": paciente["convenio"],
                },
                "datahora": datetime.now().strftime("%d/%m/%Y %H:%M"),
            }
        )

    except ValueError:
        # DeepFace levanta ValueError quando não encontra rosto no quadro
        return jsonify(
            {
                "status": "sem_rosto",
                "mensagem": "Nenhum rosto detectado. Enquadre o rosto e tente de novo.",
            }
        )
    except Exception as erro:
        return jsonify({"status": "erro", "mensagem": f"Erro no processamento: {erro}"}), 500
    finally:
        os.remove(caminho_captura)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
