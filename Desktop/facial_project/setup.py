"""
Script para preparar e organizar fotos das pessoas para o reconhecimento facial

Estrutura esperada:
known_faces/
    João/
        foto1.jpg
        foto2.jpg
    Maria/
        foto1.jpg
        foto2.jpg
"""

import os
import shutil
from pathlib import Path

def setup_known_faces():
    """Cria a estrutura de diretórios para faces conhecidas"""
    
    known_faces_dir = "known_faces"
    Path(known_faces_dir).mkdir(exist_ok=True)
    
    print("=" * 50)
    print("Setup de Faces Conhecidas")
    print("=" * 50)
    print(f"\nDiretório criado: {known_faces_dir}/")
    print("\nComo usar:")
    print("1. Crie uma pasta com o nome da pessoa em: known_faces/")
    print("   Exemplo: known_faces/João/")
    print("\n2. Coloque fotos claras da pessoa nesta pasta")
    print("   Formatos suportados: .jpg, .jpeg, .png")
    print("\n3. Use no mínimo 2-3 fotos de diferentes ângulos")
    print("\n4. Execute facial.py para iniciar o reconhecimento")
    print("\nExemplo de estrutura:")
    print("""
known_faces/
├── João/
│   ├── foto1.jpg
│   ├── foto2.jpg
│   └── foto3.jpg
├── Maria/
│   ├── foto1.jpg
│   └── foto2.jpg
└── Pedro/
    ├── frente.jpg
    └── lado.jpg
    """)
    
    # Criar exemplo
    example_dir = os.path.join(known_faces_dir, "Exemplo_Substitua_Por_Seu_Nome")
    Path(example_dir).mkdir(exist_ok=True)
    
    # Criar arquivo de instrução
    with open(os.path.join(example_dir, "LEIA_ME.txt"), "w", encoding="utf-8") as f:
        f.write("Substitua 'Exemplo_Substitua_Por_Seu_Nome' pelo seu nome\n")
        f.write("Coloque suas fotos nesta pasta\n")
        f.write("Formatos suportados: jpg, jpeg, png\n")
        f.write("Mínimo 2-3 fotos recomendado\n")
    
    print("\n✓ Exemplo de diretório criado em 'known_faces/'")
    print("✓ Agora adicione suas fotos!")

if __name__ == "__main__":
    setup_known_faces()
