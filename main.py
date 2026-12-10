from deepface import DeepFace
from webcam import reconhecimento

foto_cadastro = "img/img8.jpg"
foto_validar = reconhecimento()

if foto_validar is None:
    print("\nProcesso interrompido: Nenhuma foto foi capturada!")
else:
    print("\nBuscando usuário no banco de fotos cadastradas..")

    try:
        #Comparando as fotos com modelo Facenet512
        resultado = DeepFace.verify(
            img1_path=foto_cadastro, 
            img2_path=foto_validar,
            model_name="Facenet512",      #Troca o VGG-Face pelo Facenet512
            distance_metric="cosine",     
            enforce_detection=True        #Exige rosto nítido
        )

        distancia = resultado["distance"]
        limiar = resultado["threshold"]
        print(f"Distância calculada: {distancia:.4f} (Limiar máximo permitido: {limiar:.4f})")

        #Resultado
        if resultado["verified"]:
            print("\nCadastro encontrado")
            print("Status: LIBERADO\n")
        else:
            print("\nCadastro não encontrado")
            print("Status: NEGADO\n")

    except Exception as erro:
        print(f"\nErro no processamento da imagem: {erro}\n")