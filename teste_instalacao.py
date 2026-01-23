"""
Script de Teste e Validação
Teste rapidamente a instalação e funções
"""

import sys
import cv2
from pathlib import Path


def testar_python():
    """Testa versão do Python"""
    print("✓ Versão Python:", sys.version.split()[0])
    if sys.version_info < (3, 7):
        print("✗ Erro: Python 3.7+ necessário")
        return False
    return True


def testar_opencv():
    """Testa OpenCV"""
    try:
        print("✓ OpenCV versão:", cv2.__version__)
        return True
    except ImportError:
        print("✗ Erro: OpenCV não instalado")
        print("  Instale: pip install opencv-python")
        return False


def testar_numpy():
    """Testa NumPy"""
    try:
        import numpy as np
        print("✓ NumPy versão:", np.__version__)
        return True
    except ImportError:
        print("✗ Erro: NumPy não instalado")
        print("  Instale: pip install numpy")
        return False


def testar_pillow():
    """Testa Pillow"""
    try:
        from PIL import Image
        print("✓ Pillow instalado")
        return True
    except ImportError:
        print("✗ Erro: Pillow não instalado")
        print("  Instale: pip install pillow")
        return False


def testar_cascades():
    """Testa se cascades XML estão disponíveis"""
    cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    
    if Path(cascade_path).exists():
        print("✓ Cascades encontrados:", cascade_path)
        return True
    else:
        print("✗ Erro: Cascades XML não encontrados")
        return False


def testar_camera():
    """Testa câmera"""
    print("\nTestando câmera...")
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("✗ Erro: Câmera não foi aberta")
        print("  Verifique se câmera está conectada")
        print("  Verifique permissões de câmera no Windows")
        return False
    
    ret, frame = cap.read()
    cap.release()
    
    if not ret:
        print("✗ Erro: Não conseguiu capturar frame")
        return False
    
    print("✓ Câmera funcionando corretamente")
    print(f"  Resolução: {frame.shape[1]}x{frame.shape[0]}")
    return True


def testar_banco_dados():
    """Testa banco de dados"""
    try:
        from database import DatabaseManager
        
        # Cria banco de teste
        db = DatabaseManager("test_db.db")
        
        # Testa operações básicas
        db.cadastrar_funcionario("Teste", "001", "teste@email.com")
        funcionarios = db.listar_funcionarios()
        
        if len(funcionarios) > 0:
            print("✓ Banco de dados funcionando")
            
            # Limpa
            import os
            os.remove("test_db.db")
            return True
        else:
            print("✗ Erro: Banco de dados não está salvando dados")
            return False
    
    except Exception as e:
        print(f"✗ Erro no banco de dados: {e}")
        return False


def testar_reconhecimento():
    """Testa módulo de reconhecimento"""
    try:
        from database import DatabaseManager
        from reconhecimento import IntegracaoReconhecimento
        
        db = DatabaseManager(":memory:")  # Banco em memória para teste
        rec = IntegracaoReconhecimento(db)
        
        print("✓ Módulo de reconhecimento carregado")
        print(f"  Threshold: {rec.THRESHOLD_CONFIANCA}")
        print(f"  Diferença mínima: {rec.THRESHOLD_DIFERENCA}")
        return True
    
    except Exception as e:
        print(f"✗ Erro no reconhecimento: {e}")
        return False


def main():
    """Executa todos os testes"""
    print("=" * 60)
    print("TESTE DE INSTALAÇÃO - Sistema de Reconhecimento Facial")
    print("=" * 60)
    print()
    
    testes = [
        ("Python", testar_python),
        ("OpenCV", testar_opencv),
        ("NumPy", testar_numpy),
        ("Pillow", testar_pillow),
        ("Cascades XML", testar_cascades),
        ("Câmera", testar_camera),
        ("Banco de Dados", testar_banco_dados),
        ("Reconhecimento", testar_reconhecimento),
    ]
    
    resultados = []
    
    for nome, teste in testes:
        try:
            resultado = teste()
            resultados.append((nome, resultado))
        except Exception as e:
            print(f"✗ Erro ao testar {nome}: {e}")
            resultados.append((nome, False))
        
        print()
    
    # Resumo
    print("=" * 60)
    print("RESUMO DOS TESTES")
    print("=" * 60)
    
    passed = sum(1 for _, r in resultados if r)
    total = len(resultados)
    
    for nome, resultado in resultados:
        status = "✓ PASS" if resultado else "✗ FAIL"
        print(f"{status} - {nome}")
    
    print()
    print(f"Resultado: {passed}/{total} testes passaram")
    
    if passed == total:
        print("\n✓ Tudo OK! Sistema pronto para usar.")
        print("\nExecute: python app.py")
        return 0
    else:
        print(f"\n✗ {total - passed} teste(s) falharam")
        print("Corrija os erros acima e tente novamente")
        return 1


if __name__ == "__main__":
    sys.exit(main())
