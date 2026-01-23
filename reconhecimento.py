"""
Módulo de Reconhecimento Facial Integrado
Integra a IA de reconhecimento com o banco de dados
"""

import cv2
import numpy as np
from pathlib import Path
from typing import Tuple, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import os


@dataclass
class FaceRecognitionResult:
    """Resultado do reconhecimento facial"""
    nome: str
    funcionario_id: int
    confianca: float
    tipo_acesso: str  # 'registrado' ou 'desconhecido'


class IntegracaoReconhecimento:
    """Integra reconhecimento facial com banco de dados"""
    
    def __init__(self, db_manager, known_faces_path: str = "known_faces"):
        """
        Inicializa integração
        
        Args:
            db_manager: Instância do DatabaseManager
            known_faces_path: Caminho para pasta com rostos conhecidos
        """
        self.db = db_manager
        self.known_faces_path = known_faces_path
        self.cascade_path = self._get_cascade_path()
        self.face_cascade = cv2.CascadeClassifier(self.cascade_path)
        
        # Cache de rostos conhecidos (nome -> imagem processada)
        self.known_faces_cache = {}
        self.cache_timestamp = {}
        self.cache_ttl = timedelta(minutes=5)
        
        # Parâmetros de reconhecimento
        self.THRESHOLD_CONFIANCA = 0.75
        self.THRESHOLD_DIFERENCA = 0.15
        self.COR_REGISTRADO = (0, 255, 0)  # Verde
        self.COR_DESCONHECIDO = (0, 0, 255)  # Vermelho
        
        self._carregar_rostos_conhecidos()
    
    def _get_cascade_path(self) -> str:
        """Obtém caminho do arquivo cascade"""
        possible_paths = [
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml',
            'haarcascade_frontalface_default.xml',
        ]
        
        for path in possible_paths:
            if os.path.isfile(path):
                return path
        
        raise FileNotFoundError("Cascade XML não encontrado")
    
    def _carregar_rostos_conhecidos(self):
        """Carrega rostos conhecidos do banco de dados e sistema de arquivos"""
        funcionarios = self.db.listar_funcionarios()
        
        for func in funcionarios:
            if func['foto_path'] and os.path.isfile(func['foto_path']):
                try:
                    imagem = cv2.imread(func['foto_path'], cv2.IMREAD_GRAYSCALE)
                    if imagem is not None:
                        imagem = cv2.equalizeHist(imagem)
                        self.known_faces_cache[func['nome']] = imagem
                        self.cache_timestamp[func['nome']] = datetime.now()
                except Exception as e:
                    print(f"Erro ao carregar foto de {func['nome']}: {e}")
    
    def detectar_rostos(self, frame: np.ndarray) -> list:
        """
        Detecta rostos no frame
        
        Returns:
            Lista de (x, y, w, h) de cada rosto detectado
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        rostos = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        return rostos
    
    def _calcular_mse(self, img1: np.ndarray, img2: np.ndarray) -> float:
        """Calcula Mean Squared Error entre duas imagens"""
        if img1.shape != img2.shape:
            return float('inf')
        
        mse = np.mean((img1.astype(float) - img2.astype(float)) ** 2)
        return mse
    
    def _calcular_confianca(self, rosto_frame: np.ndarray, rosto_conhecido: np.ndarray) -> float:
        """Calcula confiança do reconhecimento (0-1, onde 1 é maior confiança)"""
        # Redimensiona para mesmo tamanho
        h, w = rosto_conhecido.shape
        rosto_frame = cv2.resize(rosto_frame, (w, h))
        
        # Equaliza histograma
        rosto_frame = cv2.equalizeHist(rosto_frame)
        
        # 1. MSE (Mean Squared Error) - peso 60%
        mse = self._calcular_mse(rosto_frame, rosto_conhecido)
        # Normaliza MSE para escala 0-1 (inverte para que maior seja melhor)
        confianca_mse = 1 - min(mse / 10000, 1)
        
        # 2. Detecção de bordas (Canny) - peso 20%
        edges_frame = cv2.Canny(rosto_frame, 50, 150)
        edges_known = cv2.Canny(rosto_conhecido, 50, 150)
        mse_edges = self._calcular_mse(edges_frame, edges_known)
        confianca_edges = 1 - min(mse_edges / 5000, 1)
        
        # 3. Correlação cruzada - peso 20%
        try:
            correlation = cv2.matchTemplate(rosto_frame, rosto_conhecido, cv2.TM_CCOEFF)
            confianca_corr = np.max(correlation) / (255 * 255)
            confianca_corr = min(1, max(0, confianca_corr))
        except:
            confianca_corr = 0
        
        # Combina os métodos com pesos
        confianca_final = (
            0.6 * confianca_mse +
            0.2 * confianca_edges +
            0.2 * confianca_corr
        )
        
        return max(0, min(1, confianca_final))
    
    def reconhecer_rosto(self, rosto_frame: np.ndarray) -> Tuple[Optional[str], float]:
        """
        Reconhece um rosto no frame
        
        Returns:
            (nome_funcionario, confianca) ou (None, 0) se não reconhecido
        """
        rosto_gray = cv2.cvtColor(rosto_frame, cv2.COLOR_BGR2GRAY)
        
        melhor_nome = None
        melhor_confianca = 0
        segunda_confianca = 0
        
        for nome, rosto_conhecido in self.known_faces_cache.items():
            confianca = self._calcular_confianca(rosto_gray, rosto_conhecido)
            
            if confianca > melhor_confianca:
                segunda_confianca = melhor_confianca
                melhor_confianca = confianca
                melhor_nome = nome
            elif confianca > segunda_confianca:
                segunda_confianca = confianca
        
        # Verifica limites de confiança
        if melhor_confianca < self.THRESHOLD_CONFIANCA:
            return None, 0
        
        # Verifica diferença entre primeiro e segundo melhor match
        if (melhor_confianca - segunda_confianca) < self.THRESHOLD_DIFERENCA:
            return None, 0
        
        return melhor_nome, melhor_confianca
    
    def processar_frame_e_registrar(self, frame: np.ndarray) -> Tuple[np.ndarray, list]:
        """
        Processa frame, reconhece rostos e registra acessos
        
        Returns:
            (frame_processado, lista_de_resultados)
        """
        rostos = self.detectar_rostos(frame)
        resultados = []
        
        for (x, y, w, h) in rostos:
            rosto_frame = frame[y:y+h, x:x+w].copy()
            
            nome, confianca = self.reconhecer_rosto(rosto_frame)
            
            if nome:
                # Rosto reconhecido
                cor = self.COR_REGISTRADO
                texto = f"{nome} ({confianca:.0%})"
                
                # Obtém ID do funcionário e registra acesso
                funcionarios = self.db.listar_funcionarios()
                func_id = next((f['id'] for f in funcionarios if f['nome'] == nome), None)
                
                if func_id:
                    self.db.registrar_acesso(func_id, tipo="entrada", confianca=confianca)
                
                resultado = FaceRecognitionResult(
                    nome=nome,
                    funcionario_id=func_id or 0,
                    confianca=confianca,
                    tipo_acesso="registrado"
                )
            else:
                # Rosto desconhecido
                cor = self.COR_DESCONHECIDO
                texto = f"Desconhecido ({confianca:.0%})"
                
                # Registra tentativa negada
                self.db.registrar_tentativa_negada(confianca=confianca)
                
                resultado = FaceRecognitionResult(
                    nome="Desconhecido",
                    funcionario_id=0,
                    confianca=confianca,
                    tipo_acesso="desconhecido"
                )
            
            # Desenha retângulo e texto
            cv2.rectangle(frame, (x, y), (x+w, y+h), cor, 2)
            cv2.putText(frame, texto, (x, y-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, cor, 2)
            
            resultados.append(resultado)
        
        return frame, resultados
    
    def capturar_foto_funcionario(self, nome_funcionario: str, frame: np.ndarray) -> str:
        """
        Captura e salva foto de um funcionário
        
        Returns:
            Caminho da foto salva
        """
        # Detecta rosto no frame
        rostos = self.detectar_rostos(frame)
        
        if not rostos:
            raise ValueError("Nenhum rosto detectado na imagem")
        
        if len(rostos) > 1:
            raise ValueError("Mais de um rosto detectado. Tente novamente com apenas uma pessoa")
        
        x, y, w, h = rostos[0]
        rosto_frame = frame[y:y+h, x:x+w]
        
        # Cria diretório
        foto_dir = Path(self.known_faces_path) / nome_funcionario
        foto_dir.mkdir(parents=True, exist_ok=True)
        
        # Salva foto
        foto_path = str(foto_dir / f"{nome_funcionario}.png")
        cv2.imwrite(foto_path, rosto_frame)
        
        # Atualiza cache
        gray = cv2.cvtColor(rosto_frame, cv2.COLOR_BGR2GRAYSCALE)
        gray = cv2.equalizeHist(gray)
        self.known_faces_cache[nome_funcionario] = gray
        self.cache_timestamp[nome_funcionario] = datetime.now()
        
        return foto_path
