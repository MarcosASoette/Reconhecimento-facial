"""
Programa principal de Reconhecimento Facial - Versão Standalone
Todos os módulos integrados em um único arquivo
"""

import sys
import os
import cv2
import numpy as np
import traceback
from pathlib import Path
from typing import Tuple, Optional


# ============================================================================
# CLASSE: Reconhecimento Facial
# ============================================================================

class FacialRecognition:
    """Sistema de reconhecimento facial com Haar Cascade e Template Matching"""
    
    def __init__(self, known_faces_dir="known_faces"):
        """Inicializa o sistema de reconhecimento facial"""
        self.known_faces_dir = known_faces_dir
        
        # Tentar carregar o cascadesclassifier
        try:
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            
            if self.face_cascade.empty():
                raise ValueError("Cascade não carregou corretamente")
        except Exception as e:
            print(f"⚠ Aviso ao carregar cascade: {e}")
            # Se falhar, tentar usar o path local
            try:
                # Verificar em várias localizações possíveis
                possible_paths = [
                    "haarcascade_frontalface_default.xml",
                    "./haarcascade_frontalface_default.xml",
                ]
                
                cascade_found = False
                for path in possible_paths:
                    if os.path.exists(path):
                        self.face_cascade = cv2.CascadeClassifier(path)
                        if not self.face_cascade.empty():
                            cascade_found = True
                            break
                
                if not cascade_found:
                    # Se ainda não encontrou, usar o padrão do OpenCV instalado
                    import cv2 as cv2_module
                    cascade_path = cv2_module.data.haarcascades + 'haarcascade_frontalface_default.xml'
                    self.face_cascade = cv2.CascadeClassifier(cascade_path)
            except Exception as e2:
                print(f"❌ Erro crítico ao carregar cascade: {e2}")
                raise
        
        Path(known_faces_dir).mkdir(exist_ok=True)
        self.known_faces = {}
        self._load_known_faces()
        
        print("✓ Sistema de Reconhecimento Facial Carregado")
        print(f"✓ Pessoas cadastradas: {len(self.known_faces)}")
    
    def _load_known_faces(self):
        """Carrega rostos conhecidos"""
        known_faces_path = Path(self.known_faces_dir)
        
        if not known_faces_path.exists():
            return
        
        for person_dir in known_faces_path.iterdir():
            if not person_dir.is_dir():
                continue
            
            person_name = person_dir.name
            self.known_faces[person_name] = []
            
            for image_path in person_dir.iterdir():
                if image_path.suffix.lower() not in ['.jpg', '.jpeg', '.png']:
                    continue
                
                try:
                    image = cv2.imread(str(image_path))
                    if image is not None:
                        image_resized = cv2.resize(image, (200, 200))
                        self.known_faces[person_name].append(image_resized)
                        print(f"  ✓ {person_name}: {image_path.name}")
                except OSError as e:
                    print(f"  ✗ Erro ao carregar {image_path}: {e}")
    
    def recognize_face_by_template(self, face_roi: np.ndarray) -> Tuple[Optional[str], float]:
        """Reconhece um rosto usando template matching"""
        best_match = None
        best_confidence = 0
        second_best_confidence = 0
        
        face_resized = cv2.resize(face_roi, (200, 200))
        gray_face = cv2.cvtColor(face_resized, cv2.COLOR_BGR2GRAY)
        gray_face = cv2.equalizeHist(gray_face)
        edges_face = cv2.Canny(gray_face, 100, 200)
        
        for person_name, known_images in self.known_faces.items():
            if not known_images:
                continue
            
            person_scores = []
            
            for known_image in known_images:
                gray_known = cv2.cvtColor(known_image, cv2.COLOR_BGR2GRAY)
                gray_known = cv2.equalizeHist(gray_known)
                edges_known = cv2.Canny(gray_known, 100, 200)
                
                diff = cv2.absdiff(gray_face, gray_known)
                mse = np.mean(diff ** 2)
                confidence_mse = max(0, 1 - (mse / 40000))
                
                diff_edges = cv2.absdiff(edges_face, edges_known)
                edge_similarity = 1 - (np.mean(diff_edges) / 255)
                confidence_edges = max(0, edge_similarity)
                
                mean_face = np.mean(gray_face)
                mean_known = np.mean(gray_known)
                std_face = np.std(gray_face)
                std_known = np.std(gray_known)
                
                if std_face > 0 and std_known > 0:
                    correlation = np.mean((gray_face - mean_face) * (gray_known - mean_known)) / (std_face * std_known)
                    confidence_ssim = (correlation + 1) / 2
                else:
                    confidence_ssim = 0
                
                confidence = (confidence_mse * 0.6 + confidence_edges * 0.2 + confidence_ssim * 0.2)
                person_scores.append(confidence)
            
            max_confidence = max(person_scores) if person_scores else 0
            
            if max_confidence > best_confidence:
                second_best_confidence = best_confidence
                best_confidence = max_confidence
                best_match = person_name
            elif max_confidence > second_best_confidence:
                second_best_confidence = max_confidence
        
        if best_confidence > 0.75 and (best_confidence - second_best_confidence) > 0.15:
            return best_match, best_confidence
        
        return None, 0
    
    def recognize_faces_webcam(self, camera_index: int = 0) -> None:
        """Reconhecimento facial em tempo real da webcam"""
        video_capture = cv2.VideoCapture(camera_index)
        
        video_capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        video_capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        if not video_capture.isOpened():
            print("❌ Erro: Câmera não disponível!")
            return
        
        print("✓ Câmera iniciada com sucesso!")
        print("Pressione 'q' para sair, 's' para capturar foto")
        print("-" * 50)
        
        try:
            frame_count = 0
            face_cache = {}
            cache_ttl = {}
            
            while True:
                ret, frame = video_capture.read()
                
                if not ret:
                    print("❌ Erro ao capturar frame")
                    break
                
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                faces = self.face_cascade.detectMultiScale(
                    gray,
                    scaleFactor=1.1,
                    minNeighbors=5,
                    minSize=(30, 30),
                    flags=cv2.CASCADE_SCALE_IMAGE
                )
                
                expired_ids = [face_id for face_id, ttl in cache_ttl.items() if ttl <= 0]
                for face_id in expired_ids:
                    del face_cache[face_id]
                    del cache_ttl[face_id]
                
                for face_id in cache_ttl:
                    cache_ttl[face_id] -= 1
                
                current_faces = {}
                for idx, (x, y, w, h) in enumerate(faces):
                    if idx in face_cache and cache_ttl[idx] > 0:
                        current_faces[idx] = face_cache[idx]
                    else:
                        face_roi = frame[y:y+h, x:x+w]
                        name, confidence = self.recognize_face_by_template(face_roi)
                        if name:
                            current_faces[idx] = (name, confidence)
                            face_cache[idx] = (name, confidence)
                            cache_ttl[idx] = 10
                
                for idx, (x, y, w, h) in enumerate(faces):
                    if idx in current_faces:
                        color = (0, 255, 0)
                        name, confidence = current_faces[idx]
                        label = f"{name} ({confidence:.0%})"
                    else:
                        color = (0, 0, 255)
                        label = "Desconhecido"
                    
                    cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
                    
                    label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_DUPLEX, 0.6, 1)[0]
                    cv2.rectangle(frame, (x, y - 35), (x + label_size[0] + 12, y), color, cv2.FILLED)
                    cv2.putText(frame, label, (x + 6, y - 6), cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
                
                info_text = f"Rostos: {len(faces)} | Cadastrados: {len(self.known_faces)}"
                cv2.putText(frame, info_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.putText(frame, "Verde = Cadastrado | Vermelho = Desconhecido", (10, 450), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                cv2.putText(frame, "Pressione 'q' para sair | 's' para capturar", (10, 470), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                
                cv2.imshow("Reconhecimento Facial - Webcam C920", frame)
                
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    print("\nEncerrando...")
                    break
                elif key == ord('s'):
                    filename = f"captura_{len(os.listdir('.'))}.jpg"
                    cv2.imwrite(filename, frame)
                    print(f"✓ Foto capturada: {filename}")
                
                frame_count += 1
        
        finally:
            video_capture.release()
            cv2.destroyAllWindows()
            print("✓ Câmera fechada.")


# ============================================================================
# FUNÇÕES DOS EXEMPLOS
# ============================================================================

def exemplo_1_basico():
    """Reconhecimento básico com webcam"""
    print("\nIniciando reconhecimento facial básico...\n")
    facial = FacialRecognition(known_faces_dir="known_faces")
    facial.recognize_faces_webcam(camera_index=0)


def exemplo_2_reconhecer_imagem():
    """Reconhecer faces em imagem estática"""
    imagem_path = "teste.jpg"
    
    if not Path(imagem_path).exists():
        print(f"❌ Arquivo {imagem_path} não encontrado")
        return
    
    facial = FacialRecognition(known_faces_dir="known_faces")
    imagem = cv2.imread(imagem_path)
    gray = cv2.cvtColor(imagem, cv2.COLOR_BGR2GRAY)
    
    faces = facial.face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
    
    print(f"\n✓ Faces detectadas: {len(faces)}\n")
    
    for i, (x, y, w, h) in enumerate(faces):
        face_roi = imagem[y:y+h, x:x+w]
        name, confidence = facial.recognize_face_by_template(face_roi)
        
        if name:
            print(f"  Face {i+1}: {name} ({confidence:.2%})")
        else:
            print(f"  Face {i+1}: Desconhecido")


def exemplo_3_adicionar_pessoa():
    """Adicionar nova pessoa ao sistema"""
    print("\n✓ Adicionar nova pessoa ao sistema")
    nome = input("Digite o nome da pessoa: ").strip()
    
    if not nome:
        print("❌ Nome inválido!")
        return
    
    person_dir = Path("known_faces") / nome
    person_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n✓ Pasta criada: {person_dir}")
    print("✓ Coloque as fotos da pessoa nesta pasta")
    print("✓ Formatos aceitos: jpg, jpeg, png")
    print(f"\n✓ Caminho: known_faces/{nome}/")


def exemplo_4_testar_camera():
    """Testar a câmera"""
    print("\nTestando câmera...\n")
    
    video_capture = cv2.VideoCapture(0)
    
    if not video_capture.isOpened():
        print("❌ Erro: Câmera não encontrada!")
        return
    
    video_capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    video_capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    print("✓ Câmera funcionando! Pressione 'q' para fechar\n")
    
    try:
        while True:
            ret, frame = video_capture.read()
            
            if not ret:
                print("❌ Erro ao capturar frame")
                break
            
            text = f"Resolucao: {frame.shape[1]}x{frame.shape[0]}"
            cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            cv2.imshow("Teste de Câmera", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    
    finally:
        video_capture.release()
        cv2.destroyAllWindows()
        print("✓ Câmera fechada")


# ============================================================================
# MENU PRINCIPAL
# ============================================================================

def main_menu():
    """Menu principal do programa"""
    while True:
        try:
            print("\n" + "=" * 50)
            print("Sistema de Reconhecimento Facial")
            print("=" * 50)
            print("\n1. Reconhecimento básico (Webcam)")
            print("2. Reconhecer em imagem estática")
            print("3. Adicionar nova pessoa")
            print("4. Testar câmera")
            print("0. Sair\n")

            opcao = input("Escolha uma opção: ").strip()

            if opcao == "1":
                try:
                    exemplo_1_basico()
                except Exception as e:
                    print(f"\n❌ Erro: {e}")
                    traceback.print_exc()
                    input("\nPressione ENTER para continuar...")

            elif opcao == "2":
                try:
                    exemplo_2_reconhecer_imagem()
                except Exception as e:
                    print(f"\n❌ Erro: {e}")
                    traceback.print_exc()
                    input("\nPressione ENTER para continuar...")

            elif opcao == "3":
                try:
                    exemplo_3_adicionar_pessoa()
                except Exception as e:
                    print(f"\n❌ Erro: {e}")
                    input("\nPressione ENTER para continuar...")

            elif opcao == "4":
                try:
                    exemplo_4_testar_camera()
                except Exception as e:
                    print(f"\n❌ Erro: {e}")
                    traceback.print_exc()
                    input("\nPressione ENTER para continuar...")

            elif opcao == "0":
                print("\n✓ Encerrando programa...")
                sys.exit(0)

            else:
                print("\n❌ Opção inválida! Tente novamente.")

        except KeyboardInterrupt:
            print("\n\n✓ Programa interrompido pelo usuário.")
            sys.exit(0)
        except Exception as e:
            print(f"\n❌ Erro inesperado: {e}")
            traceback.print_exc()
            input("\nPressione ENTER para continuar...")


if __name__ == "__main__":
    try:
        main_menu()
    except Exception as e:
        print(f"\n❌ ERRO FATAL: {e}")
        print(traceback.format_exc())
        input("\nPressione ENTER para sair...")
        sys.exit(1)

