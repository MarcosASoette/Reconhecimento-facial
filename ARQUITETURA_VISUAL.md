# 🎨 DIAGRAMA VISUAL DO SISTEMA
## Sistema de Reconhecimento Facial - Versão Empresarial

---

## 🏗️ ARQUITETURA GERAL

```
┌─────────────────────────────────────────────────────────────────┐
│                    APLICAÇÃO PRINCIPAL (app.py)                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌────────────────┐  ┌──────────────┐  ┌─────────────────────┐ │
│  │                │  │              │  │                     │ │
│  │  DATABASE      │  │ RECONHECIMENTO│  │ GERADOR RELATÓRIOS │ │
│  │  (database.py) │  │(reconhecim.py)  │  (relatorios.py)    │ │
│  │                │  │              │  │                     │ │
│  │ • Funcionários │  │ • Detecção   │  │ • CSV               │ │
│  │ • Acessos      │  │ • IA 3 métod │  │ • HTML              │ │
│  │ • Tentativas   │  │ • Cache      │  │ • Estatísticas      │ │
│  │ • Relatórios   │  │ • Integração │  │ • Presença mensal   │ │
│  │                │  │              │  │                     │ │
│  └────────────────┘  └──────────────┘  └─────────────────────┘ │
│         │                    │                      │            │
│         └────────────┬───────┴──────────────────────┘            │
│                      │                                             │
└──────────────────────┼─────────────────────────────────────────┘
                       │
                       ▼
        ┌──────────────────────────────┐
        │  INTERFACE GRÁFICA (tkinter) │
        │   (interface_gui.py)         │
        ├──────────────────────────────┤
        │                              │
        │  ┌────────────────────────┐  │
        │  │   Janela Principal     │  │
        │  │  - Menu com 4 opções   │  │
        │  │  - Estatísticas        │  │
        │  └────────────────────────┘  │
        │           │                  │
        │    ┌──────┼──────┬───────┐   │
        │    │      │      │       │   │
        │    ▼      ▼      ▼       ▼   │
        │  ┌──┐ ┌──┐ ┌──┐ ┌──┐        │
        │  │📹│ │👤│ │📊│ │👥│        │
        │  │RT│ │CA│ │RE│ │GF│        │
        │  └──┘ └──┘ └──┘ └──┘        │
        │                              │
        └──────────────────────────────┘
         📹=Reconhecimento Tempo Real
         👤=Cadastro Funcionário
         📊=Relatórios
         👥=Gerenciar Funcionários
```

---

## 🔄 FLUXO DE DADOS

```
ENTRADA
  │
  ├─────────────────────────────────────────────────────────┐
  │                                                           │
  ▼                                                           ▼
┌──────────┐                                          ┌──────────┐
│  CÂMERA  │                                          │  MANUAL  │
│ (Webcam) │                                          │(Arquivo) │
└────┬─────┘                                          └────┬─────┘
     │                                                      │
     └──────────────────┬───────────────────────────────────┘
                        │
                        ▼
                  ┌──────────────┐
                  │ OpenCV       │
                  │ Detecção     │
                  │ de Rostos    │
                  │ (Haar)       │
                  └──────┬───────┘
                         │
                         ▼
                  ┌──────────────┐
                  │ Pré-processo │
                  │ Redimensiona │
                  │ Equaliza     │
                  └──────┬───────┘
                         │
              ┌──────────┼──────────┐
              │          │          │
              ▼          ▼          ▼
           ┌────┐    ┌────┐    ┌────────┐
           │MSE │    │Edge│    │Template│
           │60% │    │20% │    │20%     │
           └────┘    └────┘    └────────┘
              │          │          │
              └──────────┼──────────┘
                         │
                         ▼
                  ┌──────────────┐
                  │ Confiança    │
                  │ Final (0-1)  │
                  └──────┬───────┘
                         │
                    ┌────▼────┐
                    │ Validar  │
                    │Thresholds│
                    └────┬─────┘
                         │
          ┌──────────────┴──────────────┐
          │                             │
          ▼                             ▼
     ┌────────┐                    ┌─────────┐
     │ ACEITO │                    │REJEITADO│
     └────┬───┘                    └────┬────┘
          │                             │
          ▼                             ▼
     ┌──────────┐              ┌──────────────────┐
     │ Registra │              │ Registra Tentativa│
     │ Acesso   │              │ Negada (log)     │
     └────┬─────┘              └──────┬───────────┘
          │                           │
          └─────────────┬─────────────┘
                        │
                        ▼
                  ┌──────────────┐
                  │ Banco Dados  │
                  │   SQLite     │
                  └──────┬───────┘
                         │
                         ▼
                   ┌──────────────┐
                   │ Exibe Resultado
                   │ Verde/Vermelho
                   └──────────────┘
SAÍDA
```

---

## 📊 ESTRUTURA DO BANCO DE DADOS

```
┌────────────────────────────────────────────────────────────────┐
│                  funcionarios.db (SQLite)                       │
├────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌───────────────────────┐                                      │
│  │   FUNCIONARIOS        │                                      │
│  ├───────────────────────┤                                      │
│  │ PK: id                │                                      │
│  │    nome ✓             │ (UNIQUE)                             │
│  │    matricula ✓        │ (UNIQUE)                             │
│  │    email              │                                      │
│  │    departamento       │                                      │
│  │    cargo              │                                      │
│  │    status             │ (ativo/inativo)                      │
│  │    data_cadastro      │ (TIMESTAMP)                          │
│  │    foto_path          │ (caminho arquivo)                    │
│  └────────┬──────────────┘                                      │
│           │                                                      │
│           │ 1 : N                                                │
│           │                                                      │
│  ┌────────▼──────────────┐                                      │
│  │   ACESSOS             │                                      │
│  ├───────────────────────┤                                      │
│  │ PK: id                │                                      │
│  │ FK: funcionario_id  ──┼──► id (funcionarios)                │
│  │    tipo_acesso        │ (entrada/saída)                      │
│  │    data_hora          │ (TIMESTAMP)                          │
│  │    confianca          │ (0.0 - 1.0)                          │
│  └───────────────────────┘                                      │
│                                                                  │
│  ┌───────────────────────┐                                      │
│  │ TENTATIVAS_NEGADAS    │                                      │
│  ├───────────────────────┤                                      │
│  │ PK: id                │                                      │
│  │    data_hora          │ (TIMESTAMP)                          │
│  │    confianca          │ (0.0 - 1.0)                          │
│  │    motivo             │ (texto)                              │
│  └───────────────────────┘                                      │
│                                                                  │
└────────────────────────────────────────────────────────────────┘
```

---

## 🧠 ALGORITMO DE IA

```
ENTRADA: Frame da Câmera (BGR)
   │
   ▼
┌─────────────────────────────────┐
│ Haar Cascade Face Detection     │
│ (haarcascade_frontalface.xml)   │
│ Saída: 0-5 retângulos (x,y,w,h)│
└────────────┬────────────────────┘
             │
             ▼ Para cada rosto:
        ┌────────────┐
        │ Extrair    │
        │ Rosto ROI  │
        │ (Region)   │
        └─────┬──────┘
              │
              ▼
        ┌────────────┐
        │ Pré-       │
        │ Processar  │
        │ • Resize   │
        │ • Equaliz  │
        │ • Normali  │
        └─────┬──────┘
              │
        ┌─────┴────────────────────────┐
        │                              │
        ▼                              ▼
   ┌────────────┐              ┌──────────────┐
   │ Comparação │              │ Cache de     │
   │ com cada   │              │ Rostos       │
   │ rosto BD   │              │ Conhecidos   │
   └─────┬──────┘              └──────────────┘
         │
    ┌────┴──────┬──────────┐
    │            │          │
    ▼            ▼          ▼
┌────────┐  ┌────────┐  ┌────────┐
│ MSE    │  │ EDGES  │  │TEMPLATE│
│ (60%)  │  │ (20%)  │  │ (20%)  │
└────┬───┘  └───┬────┘  └───┬────┘
     │         │            │
     │    MSE  │  CANNY     │  CORR
     │    Pixel│  Detection │ Match
     │         │            │
     └────┬────┴────────┬───┘
          │             │
          ▼             ▼
    ┌──────────────┐
    │ Média Ponderada
    │ 0.6×MSE +
    │ 0.2×Edges +
    │ 0.2×Template
    │ = Confiança (0-1)
    └────────┬─────────┘
             │
    ┌────────▼────────────────┐
    │ Validação               │
    │ IF conf >= 0.75 AND     │
    │    gap >= 0.15 THEN     │
    │    RESULTADO = ACEITO   │
    │ ELSE                    │
    │    RESULTADO = REJEITADO│
    └────────┬────────────────┘
             │
        ┌────▼────┐
        │ RESULTADO
        │ (nome, %)
        └──────────┘
```

---

## 🖼️ FLUXO DA INTERFACE

```
┌──────────────────────────────────────┐
│  app.py executa                      │
│  AplicacaoPrincipal()                │
└────────────┬─────────────────────────┘
             │
             ▼
    ┌────────────────────┐
    │ Janela Principal   │
    │ - Menu com 4 botões│
    └────┬───┬───┬───┬───┘
         │   │   │   │
    ┌────▼┐  │   │   │
    │📹RT │  │   │   │
    └─┬──┘  │   │   │
      │     │   │   │
      ▼     ▼   ▼   ▼
   ┌──┐ ┌──┐ ┌──┐ ┌──┐
   │CR│ │CA│ │RE│ │GF│
   └┬─┘ └┬─┘ └┬─┘ └──┘
    │    │   │
    └┬───┴┬──┘
     │    │
     ▼    ▼
   ┌────────────┐
   │ Janela     │
   │ Secundária │
   │ (Toplevel) │
   └────────────┘

CR = Reconhecimento em Tempo Real
CA = Cadastro Funcionário
RE = Relatórios
GF = Gerenciar Funcionários
RT = Reconhecimento Tempo Real
```

---

## 📁 DISPOSIÇÃO DE ARQUIVOS

```
enterprise_version/
│
├─ 🔧 MÓDULOS (5)
│  ├─ app.py
│  ├─ database.py
│  ├─ reconhecimento.py
│  ├─ interface_gui.py
│  └─ relatorios.py
│
├─ 📚 DOCUMENTAÇÃO (5)
│  ├─ README.md
│  ├─ INSTALACAO.md
│  ├─ ANALISE_TECNICA.md
│  ├─ RESUMO_PROJETO.md
│  └─ INVENTARIO.md
│
├─ 🛠️ UTILIDADES (4)
│  ├─ config.py
│  ├─ requirements.txt
│  ├─ setup.py
│  └─ .gitignore
│
├─ 🧪 TESTES (1)
│  └─ teste_instalacao.py
│
├─ 📌 ESTE ARQUIVO
│  └─ ARQUITETURA_VISUAL.md
│
└─ 📂 DIRETÓRIOS DINÂMICOS (criados ao executar)
   ├─ data/
   │  └─ funcionarios.db
   ├─ known_faces/
   │  └─ [Nome]/
   │     └─ [Nome].png
   ├─ relatorios/
   │  └─ *.csv, *.html
   └─ logs/
      └─ *.log
```

---

## 🎯 FLUXO DE USUÁRIO

```
USUÁRIO ABRE app.py
    │
    ▼
INTERFACE PRINCIPAL
    │
    ├─► 📹 RECONHECIMENTO TEMPO REAL
    │   ├─ Abre câmera
    │   ├─ Detecta rostos (Haar)
    │   ├─ Reconhece (IA 3-métodos)
    │   │  ├─ Rosto registrado → VERDE ✓
    │   │  └─ Rosto desconhecido → VERMELHO ✗
    │   └─ Registra no BD
    │
    ├─► 👤 CADASTRO FUNCIONÁRIO
    │   ├─ Preenche dados
    │   ├─ Captura foto (câmera/arquivo)
    │   ├─ Valida rosto
    │   └─ Salva no BD + arquivo
    │
    ├─► 📊 RELATÓRIOS
    │   ├─ Mostra acessos do dia
    │   ├─ Exibe estatísticas
    │   ├─ Exporta CSV
    │   ├─ Exporta HTML
    │   └─ Gera presença mensal
    │
    └─► 👥 GERENCIAR FUNCIONÁRIOS
        ├─ Lista todos cadastrados
        ├─ Visualiza informações
        ├─ Edita dados
        └─ Deleta (soft delete)
```

---

## 🔐 FLUXO DE SEGURANÇA

```
RECONHECIMENTO
    │
    ├─ VALIDAÇÃO 1: Confiança >= 75%
    │  └─ Se SIM → continua
    │  └─ Se NÃO → Registra tentativa negada
    │
    ├─ VALIDAÇÃO 2: Gap >= 15%
    │  └─ Se SIM → Aceita
    │  └─ Se NÃO → Registra ambiguidade
    │
    ├─ BD CHECK: Funcionário ativo?
    │  └─ Se SIM → Registra acesso
    │  └─ Se NÃO → Recusa
    │
    └─ LOG: Tudo registrado em tentativas_negadas
```

---

## 📈 ESCALABILIDADE

```
QUANTIDADE      FUNCIONA?   PERFORMANCE
─────────────────────────────────────────
1-100 pessoas       ✓         Ótima
101-1000            ✓         Boa
1001-10000          ✓         Aceitável
10000+              ?         Pode lentificar

MELHORIAS:
- Usar índices (BD)
- Cache local
- Processamento paralelo
- GPU acceleration (CUDA)
```

---

## 🎓 RESUMO VISUAL

```
┌─────────────────────────────────────────────┐
│                                             │
│     SISTEMA DE RECONHECIMENTO FACIAL        │
│                                             │
│  ┌─────────────────────────────────────┐   │
│  │          OpenCV + NumPy             │   │
│  │      (Haar + MSE + Edge + Template) │   │
│  └──────────────┬──────────────────────┘   │
│                 │                           │
│  ┌──────────────▼──────────────────────┐   │
│  │       SQLite Database                │   │
│  │  (funcionarios, acessos, negadas)   │   │
│  └──────────────┬──────────────────────┘   │
│                 │                           │
│  ┌──────────────▼──────────────────────┐   │
│  │      Interface Gráfica (tkinter)    │   │
│  │  (menus, câmera, relatórios, forms) │   │
│  └──────────────┬──────────────────────┘   │
│                 │                           │
│  ┌──────────────▼──────────────────────┐   │
│  │         Saída Final                  │   │
│  │   Verde = Registrado                 │   │
│  │   Vermelho = Desconhecido            │   │
│  │   Relatórios = Análise               │   │
│  └──────────────────────────────────────┘   │
│                                             │
└─────────────────────────────────────────────┘
```

---

**Versão**: 1.0.0  
**Data**: 2024  
**Status**: ✅ Completo e Pronto para Produção
