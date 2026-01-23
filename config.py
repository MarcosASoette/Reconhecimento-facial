"""
Arquivo de Configuração
Ajuste estes parâmetros conforme sua necessidade
"""

# ============================================================================
# CONFIGURAÇÕES DE RECONHECIMENTO FACIAL
# ============================================================================

# Nível mínimo de confiança para aceitar uma face (0.0 a 1.0)
# Aumentar = mais rigoroso, diminuir = mais permissivo
THRESHOLD_CONFIANCA = 0.75

# Diferença mínima entre o melhor e segundo melhor match (0.0 a 1.0)
# Previne falsas identificações quando há ambiguidade
THRESHOLD_DIFERENCA = 0.15

# Peso de cada método na confiança final
PESO_MSE = 0.60              # Mean Squared Error (pixel-level)
PESO_EDGES = 0.20            # Detecção de bordas (estrutura)
PESO_CORRELATION = 0.20      # Template matching (similaridade)

# ============================================================================
# CORES UTILIZADAS (formato BGR do OpenCV)
# ============================================================================

COR_REGISTRADO = (0, 255, 0)    # Verde - Pessoa autorizada
COR_DESCONHECIDO = (0, 0, 255)  # Vermelho - Pessoa desconhecida

# ============================================================================
# CONFIGURAÇÕES DE CÂMERA
# ============================================================================

# ID da câmera (0 = webcam padrão, 1+ = câmeras adicionais)
CAMERA_ID = 0

# Resolução da câmera
CAMERA_RESOLUCAO_LARGURA = 640
CAMERA_RESOLUCAO_ALTURA = 480

# FPS (frames por segundo) da câmera
CAMERA_FPS = 30

# ============================================================================
# CONFIGURAÇÕES DE BANCO DE DADOS
# ============================================================================

# Caminho do banco de dados SQLite
DB_CAMINHO = "data/funcionarios.db"

# Tipo de status de funcionário
STATUS_ATIVO = "ativo"
STATUS_INATIVO = "inativo"

# ============================================================================
# CONFIGURAÇÕES DE ARMAZENAMENTO
# ============================================================================

# Diretório para fotos dos funcionários
DIR_ROSTOS_CONHECIDOS = "known_faces"

# Diretório para armazenar relatórios
DIR_RELATORIOS = "relatorios"

# Diretório para logs
DIR_LOGS = "logs"

# ============================================================================
# CONFIGURAÇÕES DE INTERFACE
# ============================================================================

# Tamanho da janela principal (largura x altura)
JANELA_LARGURA = 900
JANELA_ALTURA = 600

# Fonte padrão
FONTE_SISTEMA = "Arial"
FONTE_TAMANHO_TITULO = 18
FONTE_TAMANHO_NORMAL = 12

# ============================================================================
# CONFIGURAÇÕES DE RELATÓRIOS
# ============================================================================

# Formato padrão de exportação
FORMATO_EXPORTACAO = "csv"  # csv, html, json

# Incluir gráficos nos relatórios HTML
RELATORIOS_COM_GRAFICOS = True

# ============================================================================
# CONFIGURAÇÕES DE SEGURANÇA
# ============================================================================

# Tempo de expiração de sessão (em minutos)
TEMPO_SESSAO = 30

# Tentar reconnectar à câmera automaticamente
AUTO_RECONNECT_CAMERA = True

# Tempo entre tentativas de reconexão (em segundos)
INTERVALO_RECONNECT = 3

# ============================================================================
# CONFIGURAÇÕES DE LOG
# ============================================================================

# Nível de log (DEBUG, INFO, WARNING, ERROR, CRITICAL)
LOG_NIVEL = "INFO"

# Armazenar logs em arquivo
LOG_ARQUIVO = True

# Número máximo de linhas de log (0 = ilimitado)
LOG_MAX_LINHAS = 10000

# ============================================================================
# CONFIGURAÇÕES AVANÇADAS
# ============================================================================

# Detectar "liveness" (detectar foto/vídeo fake)
DETECTAR_LIVENESS = False

# Requer confirmação para aceitar acesso
REQUER_CONFIRMACAO = False

# Tempo de cache de rostos conhecidos (em minutos)
CACHE_TTL = 5

# Aumentar detalhes de debug na console
DEBUG_MODE = False

# ============================================================================
# CONFIGURAÇÕES DE EMAIL (Opcional)
# ============================================================================

# Enviar alerta por email em caso de anomalias
EMAIL_ALERTAS = False

# Email SMTP (se EMAIL_ALERTAS = True)
EMAIL_SMTP_HOST = "smtp.gmail.com"
EMAIL_SMTP_PORT = 587
EMAIL_USUARIO = "seu_email@gmail.com"
EMAIL_SENHA = "sua_senha"
EMAIL_DESTINO = "admin@empresa.com"

# ============================================================================
# CONFIGURAÇÕES DE INTEGRAÇÃO
# ============================================================================

# API REST para integração com outros sistemas
API_HABILITADA = False
API_PORTA = 5000
API_HOST = "localhost"

# Webhook para notificações em tempo real
WEBHOOK_URL = ""
WEBHOOK_HABILITADO = False
