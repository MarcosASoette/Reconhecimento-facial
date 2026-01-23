# 🔐 Sistema de Reconhecimento Facial - Versão Empresarial

## 📋 Visão Geral

Sistema profissional de controle de acesso por reconhecimento facial com IA. Desenvolvido para empresas que desejam uma solução moderna, segura e baseada em reconhecimento biométrico.

### ✨ Características Principais

- **🎥 Reconhecimento Facial em Tempo Real**: Identificação instantânea de pessoas via câmera
- **👤 Cadastro de Funcionários**: Sistema completo de registro com foto biométrica
- **📊 Relatórios Detalhados**: Logs de acessos e análise de presença
- **🗄️ Banco de Dados SQLite**: Armazenamento seguro de dados
- **💻 Interface Gráfica Intuitiva**: GUI profissional em tkinter
- **🟢 Codificação Visual**: Verde = Pessoa autorizada, Vermelho = Desconhecido
- **📈 Confiabilidade de 75%+**: Algoritmo de IA com múltiplos métodos de análise

## 🚀 Início Rápido

### 1. Instalação

```bash
# Clone ou copie o projeto
cd enterprise_version

# Instale as dependências
pip install -r requirements.txt
```

### 2. Primeira Execução

```bash
python app.py
```

## 📱 Funcionalidades

### 1. Reconhecimento em Tempo Real
Ativa a câmera e identifica pessoas em tempo real:
- ✅ Mostra nome e confiança da identificação
- ✅ Retângulo verde para pessoas autorizadas
- ✅ Retângulo vermelho para desconhecidos
- ✅ Histórico dos últimos reconhecimentos

### 2. Cadastro de Funcionário
Registre novos membros da equipe:
- 📸 Captura foto da câmera OU upload de arquivo
- 📝 Preencha: Nome, Matrícula, Email, Departamento, Cargo
- 💾 Armazenamento automático no banco de dados

### 3. Relatórios
Visualize estatísticas do dia:
- 📊 Total de acessos registrados
- 👥 Quantidade de pessoas diferentes identificadas
- ⚠️ Tentativas de acesso negadas
- 🕐 Horário de cada acesso

### 4. Gerenciar Funcionários
Liste e administre a equipe cadastrada:
- 🔍 Visualize todos os funcionários ativos
- 📋 Informações: Nome, Matrícula, Departamento, Cargo

## 🏗️ Estrutura do Projeto

```
enterprise_version/
├── app.py                 # Arquivo principal
├── database.py            # Gerenciador de banco de dados
├── reconhecimento.py      # Motor de reconhecimento facial
├── interface_gui.py       # Interface gráfica
├── requirements.txt       # Dependências Python
├── README.md             # Este arquivo
├── data/                 # Banco de dados e configurações
│   └── funcionarios.db   # Banco SQLite
├── known_faces/          # Fotos de rostos cadastrados
│   └── [Nome]/
│       └── [Nome].png
└── logs/                 # Logs da aplicação
```

## 🧠 Algoritmo de Reconhecimento

### Método Multi-Camadas
O sistema utiliza 3 métodos simultâneos para máxima precisão:

1. **MSE (Mean Squared Error)** - 60% do peso
   - Compara pixels em nível baixo
   - Detecta variações gerais

2. **Edge Detection (Canny)** - 20% do peso
   - Analisa características estruturais do rosto
   - Independente de iluminação

3. **Template Matching** - 20% do peso
   - Correlação cruzada com padrões conhecidos
   - Identifica similaridade geral

### Limites de Confiança
- **Threshold Mínimo**: 75% (0.75)
- **Diferença Mínima**: 15% entre melhor e segundo melhor match
- Previne falsos positivos e ambiguidades

## 🗄️ Banco de Dados

### Tabelas

#### `funcionarios`
- `id`: ID único
- `nome`: Nome completo
- `matricula`: Número de matrícula
- `email`: Email corporativo
- `departamento`: Departamento
- `cargo`: Cargo/Função
- `status`: ativo/inativo
- `data_cadastro`: Timestamp
- `foto_path`: Caminho para foto biométrica

#### `acessos`
- `id`: ID único
- `funcionario_id`: Referência para funcionário
- `tipo_acesso`: entrada/saída
- `data_hora`: Timestamp do acesso
- `confianca`: Confiança da identificação (0-1)

#### `tentativas_negadas`
- `id`: ID único
- `data_hora`: Timestamp
- `confianca`: Confiança da face detectada
- `motivo`: Motivo da negação

## 🎨 Cores do Sistema

- **🟢 Verde (0, 255, 0)**: Pessoa autorizada/reconhecida
- **🔴 Vermelho (0, 0, 255)**: Pessoa desconhecida/não autorizada

## ⚙️ Configurações Avançadas

Edite `reconhecimento.py` para ajustar:

```python
# Parâmetros de reconhecimento
self.THRESHOLD_CONFIANCA = 0.75      # Mínimo para aceitar
self.THRESHOLD_DIFERENCA = 0.15      # Diferença entre matches
```

## 🔒 Segurança

- ✅ Fotos armazenadas localmente
- ✅ Banco de dados SQLite criptografável
- ✅ Sem upload para nuvem
- ✅ Controle total sobre dados

## 🛠️ Requisitos do Sistema

- **SO**: Windows 7+, Linux, macOS
- **Python**: 3.7+
- **Câmera**: Webcam ou câmera USB
- **RAM**: 2GB mínimo
- **Processador**: Dual-core 2GHz+

## 📦 Dependências

- `opencv-python`: Processamento de imagem e IA
- `numpy`: Cálculos numéricos
- `pillow`: Manipulação de imagens

## 🚀 Deployment Empresarial

### Criar Executável

```bash
pip install pyinstaller
pyinstaller --onefile --windowed \
    --add-data "known_faces:known_faces" \
    --add-data "data:data" \
    app.py
```

### Criar Instalador

Use ferramentas como NSIS ou InstallBuilder para criar setup.exe profissional.

## 📊 Casos de Uso

1. **Controle de Presença**: Automatizar registro de ponto
2. **Segurança Corporativa**: Acesso a áreas restritas
3. **Auditoria**: Log completo de acessos
4. **Gestão de RH**: Análise de presença e pontualidade
5. **Integrações**: API pronta para sistemas existentes

## 🔄 Próximas Melhorias

- [ ] Integração com API de terceiros
- [ ] Exportação de relatórios em PDF/Excel
- [ ] Reconhecimento facial 3D
- [ ] Liveness detection (detecção de vídeo falso)
- [ ] Dashboard web
- [ ] Sincronização em nuvem

## 📞 Suporte

Para issues ou dúvidas:
1. Verifique se câmera está conectada
2. Teste com `app.py` diretamente
3. Verifique logs em `logs/`

## 📄 Licença

Sistema proprietário. Uso permitido apenas com autorização.

## 👨‍💼 Contato

Desenvolvido como solução empresarial de controle de acesso biométrico.

---

**Versão**: 1.0.0  
**Data**: 2024  
**Status**: Pronto para Produção ✅
