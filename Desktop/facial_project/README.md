# Reconhecimento Facial - Programa Executável

## 📋 Como usar o programa

### Opção 1: Executar o programa (.exe)
1. Vá até a pasta `dist/`
2. Duplo clique em `main.exe`
3. Escolha uma das opções no menu

### Opção 2: Usar o arquivo batch
1. Duplo clique em `Reconhecimento_Facial.bat` na raiz do projeto
2. O programa abrirá automaticamente

### Opção 3: Executar pelo Python
```bash
python main.py
```

## 🎯 Funcionalidades do programa

1. **Reconhecimento básico** - Usa a webcam para reconhecer pessoas
   - Verde: Pessoa cadastrada
   - Vermelho: Pessoa desconhecida

2. **Reconhecer em imagem** - Analisa uma imagem estática (teste.jpg)

3. **Adicionar nova pessoa** - Cria pasta para cadastrar fotos de uma nova pessoa

4. **Testar câmera** - Verifica se a webcam está funcionando

## 📁 Estrutura de diretórios

```
facial_project/
├── dist/
│   └── main.exe              # ⭐ Executável (use este!)
├── known_faces/
│   ├── Marcos/
│   │   └── Marcos.png        # Fotos da pessoa cadastrada
│   └── NovasPessoas/         # Adicione pastas com nomes
│       └── foto1.jpg
├── facial.py                 # Código principal de reconhecimento
├── exemplos.py               # Exemplos de uso
├── main.py                   # Script principal
├── Reconhecimento_Facial.bat # Atalho para executar
└── README.md                 # Este arquivo
```

## 🔧 Como adicionar novas pessoas

1. Crie uma pasta em `known_faces/` com o nome da pessoa
2. Coloque pelo menos 2-3 fotos claras do rosto da pessoa
3. Formatos aceitos: .jpg, .jpeg, .png
4. Execute o programa e escolha a opção 1 (Reconhecimento básico)

### Exemplo:
```
known_faces/
├── Marcos/
│   ├── marco1.jpg
│   ├── marco2.jpg
│   └── marco3.png
├── João/
│   ├── joao1.jpg
│   └── joao2.jpg
└── Maria/
    ├── maria1.jpg
    └── maria2.jpg
```

## ⚙️ Requisitos

- Windows 10 ou superior
- Webcam conectada (para funcionalidades de reconhecimento em tempo real)
- Pelo menos 500MB de espaço em disco

## 🚀 Criar novo executável

Se fizer alterações no código e quiser gerar um novo executável:

```bash
# Com Python instalado
pip install pyinstaller
pyinstaller --onefile --console main.py
```

O novo executável será criado em `dist/main.exe`

## 📝 Controles de teclado

Durante o reconhecimento:
- **q**: Sair do programa
- **s**: Capturar e salvar uma foto

## ⚠️ Notas importantes

1. A primeira execução pode levar alguns segundos (carrega os modelos)
2. Quanto mais fotos de uma pessoa, melhor o reconhecimento
3. Fotos com boa iluminação geram melhores resultados
4. O programa reconhece melhor se o rosto estiver de frente para a câmera

## 🐛 Troubleshooting

### "Erro: Câmera não encontrada"
- Verifique se a webcam está conectada
- Verifique as permissões de câmera do Windows
- Reinicie o programa

### "Pessoa não é reconhecida"
- Adicione mais fotos da pessoa (mínimo 3)
- Use fotos com boa iluminação
- Tire fotos de diferentes ângulos

### "Arquivo não encontrado"
- Certifique-se que a pasta `known_faces/` existe
- Coloque as fotos no local correto

## 📞 Suporte

Para reportar problemas ou sugestões, verifique o código em `facial.py` e `exemplos.py`.

---

**Versão**: 1.0  
**Data**: Janeiro 2026  
**Autor**: Facial Recognition Project
