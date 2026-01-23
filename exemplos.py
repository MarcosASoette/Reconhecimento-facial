"""
Exemplos avançados de uso do sistema de reconhecimento facial
"""

from facial import FacialRecognition
import cv2
from pathlib import Path


def exemplo_1_basico():
    """Exemplo básico: Iniciar reconhecimento com a webcam"""
    print("Iniciando reconhecimento facial básico...\n")
    
    facial = FacialRecognition(known_faces_dir="known_faces")
    facial.recognize_faces_webcam(camera_index=0)


def exemplo_2_reconhecer_imagem():
    """Exemplo: Reconhecer faces em uma imagem estática"""
    
    imagem_path = "teste.jpg"  # Coloque o caminho da sua imagem
    
    if not Path(imagem_path).exists():
        print(f"Arquivo {imagem_path} não encontrado")
        return
    
    facial = FacialRecognition(known_faces_dir="known_faces")
    
    # Carregar imagem
    imagem = cv2.imread(imagem_path)
    gray = cv2.cvtColor(imagem, cv2.COLOR_BGR2GRAY)
    
    # Detectar faces
    faces = facial.face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30)
    )
    
    print(f"Faces detectadas: {len(faces)}\n")
    
    for i, (x, y, w, h) in enumerate(faces):
        face_roi = imagem[y:y+h, x:x+w]
        name, confidence = facial.recognize_face_by_template(face_roi)
        
        if name:
            print(f"Face {i+1}: {name} ({confidence:.2%})")
        else:
            print(f"Face {i+1}: Desconhecido")



def exemplo_3_adicionar_pessoa():
    """Exemplo: Script para adicionar nova pessoa ao banco de dados"""
    
    print("Adicionar nova pessoa ao sistema")
    nome = input("Digite o nome da pessoa: ").strip()
    
    person_dir = Path("known_faces") / nome
    person_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\nPasta criada: {person_dir}")
    print("Coloque as fotos da pessoa nesta pasta")
    print("Formatos: jpg, jpeg, png")
    print(f"\nCaminho: known_faces/{nome}/")


def exemplo_4_testar_camera():
    """Exemplo: Apenas testar a câmera sem reconhecimento"""
    
    print("Testando câmera C920...")
    
    video_capture = cv2.VideoCapture(0)
    
    if not video_capture.isOpened():
        print("Erro: Câmera não encontrada!")
        return
    
    # Configurações da câmera
    video_capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    video_capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    print("Câmera funcionando! Pressione 'q' para fechar")
    
    try:
        while True:
            ret, frame = video_capture.read()
            
            if not ret:
                print("Erro ao capturar frame")
                break
            
            # Informações da câmera
            height, width = frame.shape[:2]
            text = f"Resolução: {width}x{height}"
            
            cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.7, (0, 255, 0), 2)
            cv2.imshow("Teste de Câmera", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    
    finally:
        video_capture.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    print("=" * 50)
    print("Exemplos de Uso - Reconhecimento Facial")
    print("=" * 50)
    print("\n1. Reconhecimento básico")
    print("2. Reconhecer em imagem estática")
    print("3. Adicionar nova pessoa")
    print("4. Testar câmera")
    print("0. Sair")
    
    opcao = input("\nEscolha uma opção: ")
    
    if opcao == "1":
        exemplo_1_basico()
    elif opcao == "2":
        exemplo_2_reconhecer_imagem()
    elif opcao == "3":
        exemplo_3_adicionar_pessoa()
    elif opcao == "4":
        exemplo_4_testar_camera()
    elif opcao == "0":
        print("Saindo...")
    else:
        print("Opção inválida!")
