import cv2
import numpy as np
import os
from pathlib import Path
from typing import Tuple, Optional

class FacialRecognition:
    def __init__(self, known_faces_dir="known_faces"):
        """
        Inicializa o sistema de reconhecimento facial com detector Haar Cascade
        
        Args:
            known_faces_dir: Diretório contendo fotos de pessoas conhecidas
                            Estrutura: known_faces_dir/nome_pessoa/*.jpg
        """
        self.known_faces_dir = known_faces_dir
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        # Criar diretório se não existir
        Path(known_faces_dir).mkdir(exist_ok=True)
        
        # Carregar rostos conhecidos
        self.known_faces = {}  # {'nome': [imagem1, imagem2, ...]}
        self._load_known_faces()
        
        print("Sistema de Reconhecimento Facial Carregado (Haar Cascade + Template Matching)")
        print(f"Pessoas cadastradas: {len(self.known_faces)}")
    
    def _load_known_faces(self):
        """Carrega todos os rostos conhecidos do diretório"""
        known_faces_path = Path(self.known_faces_dir)
        
        if not known_faces_path.exists():
            return
        
        # Iterar pelas pastas de pessoas
        for person_dir in known_faces_path.iterdir():
            if not person_dir.is_dir():
                continue
            
            person_name = person_dir.name
            self.known_faces[person_name] = []
            
            # Iterar pelas imagens da pessoa
            for image_path in person_dir.iterdir():
                if image_path.suffix.lower() not in ['.jpg', '.jpeg', '.png']:
                    continue
                
                try:
                    # Carregar imagem
                    image = cv2.imread(str(image_path))
                    if image is not None:
                        # Redimensionar para padrão
                        image_resized = cv2.resize(image, (200, 200))
                        self.known_faces[person_name].append(image_resized)
                        print(f"✓ Carregado: {person_name} ({image_path.name})")
                except OSError as e:
                    print(f"✗ Erro ao carregar {image_path}: {e}")
    
    def recognize_face_by_template(self, face_roi: np.ndarray) -> Tuple[Optional[str], float]:
        """Reconhece um rosto usando template matching com múltiplas técnicas
        
        Args:
            face_roi: Região de interesse contendo o rosto
            
        Returns:
            (nome_pessoa, confiança) ou (None, 0)
        """
        best_match = None
        best_confidence = 0
        second_best_confidence = 0
        
        # Normalizar o rosto detectado
        face_resized = cv2.resize(face_roi, (200, 200))
        gray_face = cv2.cvtColor(face_resized, cv2.COLOR_BGR2GRAY)
        
        # Equalizção de histograma para melhorar comparação
        gray_face = cv2.equalizeHist(gray_face)
        
        # Extrair features usando Canny para melhor comparação de estrutura
        edges_face = cv2.Canny(gray_face, 100, 200)
        
        for person_name, known_images in self.known_faces.items():
            if not known_images:
                continue
            
            person_scores = []
            
            for known_image in known_images:
                # Converter e normalizar imagem conhecida
                gray_known = cv2.cvtColor(known_image, cv2.COLOR_BGR2GRAY)
                gray_known = cv2.equalizeHist(gray_known)
                edges_known = cv2.Canny(gray_known, 100, 200)
                
                # Método 1: Diferença absoluta (MSE) - mais rigoroso
                diff = cv2.absdiff(gray_face, gray_known)
                mse = np.mean(diff ** 2)
                # Dividir por 65025 torna a escala bem pequena, usar 40000 para ser mais rigoroso
                confidence_mse = max(0, 1 - (mse / 40000))
                
                # Método 2: Comparação de edges (estrutura)
                diff_edges = cv2.absdiff(edges_face, edges_known)
                edge_similarity = 1 - (np.mean(diff_edges) / 255)
                confidence_edges = max(0, edge_similarity)
                
                # Método 3: Diferença Estrutural (SSIM simplificado)
                mean_face = np.mean(gray_face)
                mean_known = np.mean(gray_known)
                std_face = np.std(gray_face)
                std_known = np.std(gray_known)
                
                if std_face > 0 and std_known > 0:
                    correlation = np.mean((gray_face - mean_face) * (gray_known - mean_known)) / (std_face * std_known)
                    confidence_ssim = (correlation + 1) / 2  # Normalizar para 0-1
                else:
                    confidence_ssim = 0
                
                # Média ponderada dos métodos (dar mais peso ao MSE)
                confidence = (confidence_mse * 0.6 + confidence_edges * 0.2 + confidence_ssim * 0.2)
                person_scores.append(confidence)
            
            # Usar a melhor confiança para essa pessoa
            max_confidence = max(person_scores) if person_scores else 0
            
            # Rastrear segunda melhor confiança para validação
            if max_confidence > best_confidence:
                second_best_confidence = best_confidence
                best_confidence = max_confidence
                best_match = person_name
            elif max_confidence > second_best_confidence:
                second_best_confidence = max_confidence
        
        # Threshold bem mais alto + validação: 
        # A melhor match deve ser SIGNIFICATIVAMENTE melhor que a segunda melhor
        if best_confidence > 0.75 and (best_confidence - second_best_confidence) > 0.15:
            return best_match, best_confidence
        
        return None, 0
    
    def recognize_faces_webcam(self, camera_index: int = 0) -> None:
        """
        Inicia o reconhecimento facial em tempo real da webcam
        
        Args:
            camera_index: Índice da câmera (0 para webcam padrão)
        """
        # Abrir webcam
        video_capture = cv2.VideoCapture(camera_index)
        
        # Ajustar resolução para melhor desempenho
        video_capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        video_capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        if not video_capture.isOpened():
            print("Erro: Não foi possível acessar a câmera!")
            return
        
        print("✓ Câmera C920 iniciada com sucesso!")
        print("Pressione 'q' para sair, 's' para capturar foto")
        print("-" * 50)
        
        try:
            frame_count = 0
            face_cache = {}  # Cache de reconhecimento com suavização temporal
            cache_ttl = {}   # Tempo de vida do cache para cada face
            
            while True:
                ret, frame = video_capture.read()
                
                if not ret:
                    print("Erro ao capturar frame da câmera")
                    break
                
                # Converter para escala de cinza para detecção
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                # Detectar faces
                faces = self.face_cascade.detectMultiScale(
                    gray,
                    scaleFactor=1.1,
                    minNeighbors=5,
                    minSize=(30, 30),
                    flags=cv2.CASCADE_SCALE_IMAGE
                )
                
                # Atualizar cache - decrementar TTL
                expired_ids = [face_id for face_id, ttl in cache_ttl.items() if ttl <= 0]
                for face_id in expired_ids:
                    del face_cache[face_id]
                    del cache_ttl[face_id]
                
                # Decrementar TTL de faces em cache
                for face_id in cache_ttl:
                    cache_ttl[face_id] -= 1
                
                # Reconhecer faces continuamente (a cada frame)
                current_faces = {}
                for idx, (x, y, w, h) in enumerate(faces):
                    # Usar cache se disponível (suavização temporal)
                    if idx in face_cache and cache_ttl[idx] > 0:
                        current_faces[idx] = face_cache[idx]
                    else:
                        # Reconhecer face
                        face_roi = frame[y:y+h, x:x+w]
                        name, confidence = self.recognize_face_by_template(face_roi)
                        if name:
                            current_faces[idx] = (name, confidence)
                            # Adicionar ao cache com TTL de 10 frames
                            face_cache[idx] = (name, confidence)
                            cache_ttl[idx] = 10
                
                # Desenhar retângulos ao redor das faces detectadas
                for idx, (x, y, w, h) in enumerate(faces):
                    # Determinar cor e label
                    if idx in current_faces:
                        # Verde para pessoas cadastradas
                        color = (0, 255, 0)
                        name, confidence = current_faces[idx]
                        label = f"{name} ({confidence:.0%})"
                    else:
                        # Vermelho para pessoas desconhecidas
                        color = (0, 0, 255)
                        label = "Desconhecido"
                    
                    # Desenhar retângulo
                    cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
                    
                    # Desenhar label com fundo
                    label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_DUPLEX, 0.6, 1)[0]
                    cv2.rectangle(
                        frame, 
                        (x, y - 35), 
                        (x + label_size[0] + 12, y), 
                        color, 
                        cv2.FILLED
                    )
                    cv2.putText(
                        frame, 
                        label, 
                        (x + 6, y - 6),
                        cv2.FONT_HERSHEY_DUPLEX, 
                        0.6, 
                        (255, 255, 255), 
                        1
                    )
                
                # Mostrar informações
                info_text = f"Rostos detectados: {len(faces)} | Cadastrados: {len(self.known_faces)}"
                cv2.putText(
                    frame,
                    info_text,
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2
                )
                
                # Legenda de cores
                cv2.putText(
                    frame,
                    "Verde = Cadastrado | Vermelho = Desconhecido",
                    (10, 450),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 255),
                    1
                )
                
                cv2.putText(
                    frame,
                    "Pressione 'q' para sair | 's' para capturar",
                    (10, 470),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 255),
                    1
                )
                
                # Exibir frame
                cv2.imshow("Reconhecimento Facial - Webcam C920", frame)
                
                # Controles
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
            print("Câmera fechada.")


def main():
    """Função principal"""
    print("=" * 50)
    print("Sistema de Reconhecimento Facial")
    print("=" * 50)
    
    # Criar instância
    facial_recognition = FacialRecognition(known_faces_dir="known_faces")
    
    # Iniciar reconhecimento
    facial_recognition.recognize_faces_webcam(camera_index=0)


if __name__ == "__main__":
    main()
