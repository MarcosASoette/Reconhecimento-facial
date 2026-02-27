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
        
        # Sistema de estabilização (evita piscar)
        self.ultimo_reconhecimento = {}  # {posição_rosto: (nome, confiança, timestamp, contador)}
        self.frames_necessarios = 3  # Frames consecutivos para confirmar
        self.timeout_reconhecimento = timedelta(seconds=2)  # Mantém reconhecimento por 2s
        
        # Sistema de cooldown para registros (evita registros duplicados)
        self.ultimo_acesso_registrado = {}  # {funcionario_id: timestamp}
        self.cooldown_acesso = timedelta(minutes=5)  # Não registrar se já acessou nos últimos 5 minutos
        self.ultima_tentativa_negada = None  # Timestamp da última tentativa negada
        self.cooldown_tentativa_negada = timedelta(seconds=30)  # Uma tentativa negada a cada 30 segundos
        
        # Cache de lista de funcionários para evitar consultas repetidas ao BD
        self.funcionarios_cache = []
        self.funcionarios_cache_time = None
        self.funcionarios_cache_ttl = timedelta(minutes=1)
        
        # Parâmetros de reconhecimento
        self.THRESHOLD_CONFIANCA = 0.55  # Reduzido de 0.75 para 0.55
        self.THRESHOLD_DIFERENCA = 0.10  # Reduzido de 0.15 para 0.10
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
            foto_path = func.get('foto_path')
            if foto_path and os.path.isfile(foto_path):
                try:
                    imagem = cv2.imread(foto_path, cv2.IMREAD_GRAYSCALE)
                    if imagem is not None:
                        imagem = cv2.equalizeHist(imagem)
                        self.known_faces_cache[func['nome']] = imagem
                        self.cache_timestamp[func['nome']] = datetime.now()
                except (OSError, RuntimeError, ValueError) as e:
                    print(f"[ERRO] Falha ao carregar foto de {func['nome']}: {e}")
    
    def _obter_funcionarios_cached(self):
        """Obtém lista de funcionários com cache para evitar consultas repetidas ao BD"""
        agora = datetime.now()
        
        # Se o cache não existe ou expirou, atualiza
        if (self.funcionarios_cache_time is None or 
            agora - self.funcionarios_cache_time > self.funcionarios_cache_ttl):
            self.funcionarios_cache = self.db.listar_funcionarios()
            self.funcionarios_cache_time = agora
        
        return self.funcionarios_cache
    
    def detectar_rostos(self, frame: np.ndarray) -> list:
        """
        Detecta rostos no frame
        
        Returns:
            Lista de (x, y, w, h) de cada rosto detectado
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        # Melhorar equalização para diferentes condições de iluminação
        gray = cv2.equalizeHist(gray)
        
        # Parâmetros mais tolerantes para detectar rostos em mais ângulos
        # scaleFactor: 1.1 (mais preciso, detecta em mais escalas)
        # minNeighbors: 3 (reduzido para ser menos rigoroso)
        # minSize: (30, 30) (tamanho mínimo do rosto)
        rostos = self.face_cascade.detectMultiScale(
            gray, 
            scaleFactor=1.1, 
            minNeighbors=3,
            minSize=(30, 30),
            flags=cv2.CASCADE_SCALE_IMAGE
        )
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
        except (RuntimeError, ValueError):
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
        agora = datetime.now()
        
        # Limpa reconhecimentos expirados
        posicoes_para_remover = []
        for pos_key, (_, _, timestamp, _) in self.ultimo_reconhecimento.items():
            if agora - timestamp > self.timeout_reconhecimento:
                posicoes_para_remover.append(pos_key)
        for pos in posicoes_para_remover:
            del self.ultimo_reconhecimento[pos]
        
        for idx, (x, y, w, h) in enumerate(rostos):
            rosto_frame = frame[y:y+h, x:x+w].copy()
            pos_key = f"rosto_{idx}"
            
            nome, confianca = self.reconhecer_rosto(rosto_frame)
            
            # Sistema de estabilização
            if pos_key in self.ultimo_reconhecimento:
                ultimo_nome, ultima_confianca, _ultimo_tempo, contador = self.ultimo_reconhecimento[pos_key]
                
                if nome == ultimo_nome:
                    # Mesmo reconhecimento, incrementa contador
                    contador += 1
                    self.ultimo_reconhecimento[pos_key] = (nome, confianca, agora, contador)
                    
                    # Usa o reconhecimento se atingiu frames necessários
                    if contador >= self.frames_necessarios:
                        nome_final = nome
                        confianca_final = confianca
                    else:
                        # Ainda estabilizando, usa o anterior se existir
                        nome_final = ultimo_nome if contador >= 1 else None
                        confianca_final = ultima_confianca if contador >= 1 else 0
                else:
                    # Reconhecimento diferente, reinicia contador
                    self.ultimo_reconhecimento[pos_key] = (nome, confianca, agora, 1)
                    # Mantém o anterior até confirmar o novo
                    nome_final = ultimo_nome
                    confianca_final = ultima_confianca
            else:
                # Primeiro reconhecimento desta posição
                self.ultimo_reconhecimento[pos_key] = (nome, confianca, agora, 1)
                nome_final = None  # Aguarda estabilização
                confianca_final = 0
            
            if nome_final:
                # Rosto reconhecido e estabilizado
                cor = self.COR_REGISTRADO
                texto = f"{nome_final} ({confianca_final:.0%})"
                
                # Desenha retângulo e texto
                cv2.rectangle(frame, (x, y), (x+w, y+h), cor, 2)
                cv2.putText(frame, texto, (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, cor, 2)
                
                # Obtém ID do funcionário (com cache)
                funcionarios = self._obter_funcionarios_cached()
                func_id = next((f['id'] for f in funcionarios if f['nome'] == nome_final), None)
                
                # Registra acesso apenas se passou o cooldown
                if func_id:
                    pode_registrar = False
                    if func_id not in self.ultimo_acesso_registrado:
                        pode_registrar = True
                    else:
                        tempo_desde_ultimo = agora - self.ultimo_acesso_registrado[func_id]
                        if tempo_desde_ultimo > self.cooldown_acesso:
                            pode_registrar = True
                    
                    if pode_registrar:
                        self.db.registrar_acesso(func_id, tipo="entrada", confianca=confianca_final)
                        self.ultimo_acesso_registrado[func_id] = agora
                
                resultado = FaceRecognitionResult(
                    nome=nome_final,
                    funcionario_id=func_id or 0,
                    confianca=confianca_final,
                    tipo_acesso="registrado"
                )
                resultados.append(resultado)
            else:
                # Rosto não estabilizado ou desconhecido
                # Só mostra se realmente for desconhecido após estabilização
                if pos_key in self.ultimo_reconhecimento:
                    _, _, _, contador = self.ultimo_reconhecimento[pos_key]
                    if contador >= self.frames_necessarios and nome is None:
                        # Confirmado como desconhecido
                        cor = self.COR_DESCONHECIDO
                        texto = "Desconhecido (0%)"
                        
                        # Desenha retângulo e texto
                        cv2.rectangle(frame, (x, y), (x+w, y+h), cor, 2)
                        cv2.putText(frame, texto, (x, y-10), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, cor, 2)
                        
                        # Registra tentativa negada apenas se passou o cooldown
                        pode_registrar_negada = False
                        if self.ultima_tentativa_negada is None:
                            pode_registrar_negada = True
                        else:
                            tempo_desde_ultima = agora - self.ultima_tentativa_negada
                            if tempo_desde_ultima > self.cooldown_tentativa_negada:
                                pode_registrar_negada = True
                        
                        if pode_registrar_negada:
                            self.db.registrar_tentativa_negada(confianca=0)
                            self.ultima_tentativa_negada = agora
                        
                        resultado = FaceRecognitionResult(
                            nome="Desconhecido",
                            funcionario_id=0,
                            confianca=0,
                            tipo_acesso="desconhecido"
                        )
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
        
        if len(rostos) == 0:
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
        gray = cv2.cvtColor(rosto_frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)
        self.known_faces_cache[nome_funcionario] = gray
        self.cache_timestamp[nome_funcionario] = datetime.now()
        
        return foto_path
