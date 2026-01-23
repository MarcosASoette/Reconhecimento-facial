# Guia de Instalação e Uso

## 1. Pré-requisitos

- Windows 7 ou superior (ou Linux/macOS)
- Python 3.7 ou superior
- Câmera conectada ao computador
- Conexão de internet (apenas para instalar dependências)

## 2. Instalação Passo a Passo

### Windows

#### 2.1 Instalar Python
1. Baixe Python em https://www.python.org/downloads/
2. Durante a instalação, marque "Add Python to PATH"
3. Conclua a instalação

#### 2.2 Baixar o Projeto
1. Extraia os arquivos do projeto em um local seguro, ex: `C:\Programas\SistemaReconhecimento`

#### 2.3 Instalar Dependências
1. Abra Prompt de Comando (cmd)
2. Navegue até a pasta do projeto:
   ```cmd
   cd C:\Programas\SistemaReconhecimento\enterprise_version
   ```
3. Instale as dependências:
   ```cmd
   pip install -r requirements.txt
   ```

#### 2.4 Primeira Execução
1. No Prompt de Comando, na pasta do projeto:
   ```cmd
   python app.py
   ```

### Linux

```bash
# Instale Python 3 (se não estiver instalado)
sudo apt-get update
sudo apt-get install python3 python3-pip

# Navegue até a pasta
cd ~/SistemaReconhecimento/enterprise_version

# Instale dependências
pip install -r requirements.txt

# Execute
python app.py
```

### macOS

```bash
# Instale Homebrew (se não estiver instalado)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Instale Python 3
brew install python3

# Navegue até a pasta
cd ~/SistemaReconhecimento/enterprise_version

# Instale dependências
pip install -r requirements.txt

# Execute
python app.py
```

## 3. Primeira Vez Usando

### Criar Atalho no Desktop (Windows)

1. Abra Notepad
2. Paste o seguinte:
```batch
@echo off
cd /d C:\Programas\SistemaReconhecimento\enterprise_version
python app.py
pause
```
3. Salve como `Reconhecimento_Facial.bat`
4. Mova para o Desktop

### Ou Criar Atalho Direto

1. Clique direito no Desktop
2. Novo > Atalho
3. Cole: `python C:\Programas\SistemaReconhecimento\enterprise_version\app.py`
4. Próximo e finalize

## 4. Como Usar a Aplicação

### Tela Principal
- 4 opções principais de acesso
- Menu intuitivo e visual
- Estatísticas em tempo real

### Cadastrar Funcionário
1. Clique em "👤 Cadastrar Funcionário"
2. Preencha os dados básicos
3. Tire uma foto da câmera (recomendado) ou upload
4. Clique em "Cadastrar"

**Dicas:**
- Boa iluminação frontal
- Rosto centralizado na câmera
- Sem óculos de sol ou chapéus
- Background neutro é melhor

### Reconhecimento em Tempo Real
1. Clique em "🎥 Reconhecimento em Tempo Real"
2. Clique "Iniciar Câmera"
3. A câmera abrirá e começará a identificar pessoas
4. Retângulo **verde** = pessoa cadastrada
5. Retângulo **vermelho** = pessoa desconhecida

### Ver Relatórios
1. Clique em "📊 Relatórios"
2. Escolha o formato (CSV, HTML, etc)
3. Arquivo será salvo em `relatorios/`

### Gerenciar Funcionários
1. Clique em "👥 Gerenciar Funcionários"
2. Visualize lista de cadastros

## 5. Estrutura de Pastas

Após primeira execução, será criado:

```
enterprise_version/
├── app.py                    (Arquivo principal)
├── database.py              (Banco de dados)
├── reconhecimento.py        (IA de reconhecimento)
├── interface_gui.py         (Interface gráfica)
├── relatorios.py            (Gerador de relatórios)
├── requirements.txt         (Dependências)
├── README.md                (Manual)
├── data/
│   └── funcionarios.db      (Banco de dados SQLite)
├── known_faces/             (Fotos dos funcionários)
│   ├── João/
│   ├── Maria/
│   └── Pedro/
├── relatorios/              (Relatórios gerados)
└── logs/                    (Logs da aplicação)
```

## 6. Solução de Problemas

### Erro: "ModuleNotFoundError: No module named 'cv2'"
**Solução:** Reinstale opencv
```cmd
pip install --upgrade opencv-python
```

### Erro: "Camera not found"
**Solução:**
- Verifique se câmera está conectada
- Verifique em Configurações > Privacidade se Python tem permissão

### Aplicação fica lenta
**Solução:**
- Feche outros programas
- Aumente RAM se possível
- Reduza resolução da câmera

### Reconhecimento impreciso
**Solução:**
- Melhore a iluminação
- Tire fotos claras do cadastro
- Use óculos sempre (se usa) na foto
- Aumente threshold em `reconhecimento.py`

## 7. Melhorias Recomendadas

Para ambientes corporativos:

1. **Criar Installer**
   ```cmd
   pip install pyinstaller
   pyinstaller --onefile --windowed app.py
   ```

2. **Backup Automático do Banco**
   - Copie `data/funcionarios.db` regularmente
   - Guarde em local seguro

3. **Integração com Sistema**
   - Ponto eletrônico
   - Sistema de RH existente
   - Controle de acesso físico

4. **Aumentar Segurança**
   - Criptografe o banco de dados
   - Use VPN para acesso remoto
   - Configure backup em nuvem

## 8. Contato e Suporte

Para dúvidas ou problemas:
1. Consulte o README.md
2. Verifique os logs em `logs/`
3. Teste a câmera com outro programa

---

**Versão:** 1.0.0  
**Última atualização:** 2024
