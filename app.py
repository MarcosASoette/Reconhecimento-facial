"""
Sistema de Reconhecimento Facial - Versão Empresarial
Aplicação completa com GUI, Banco de Dados e Reconhecimento de IA
"""

import sys
from pathlib import Path

# Importa módulos
from database import DatabaseManager
from reconhecimento import IntegracaoReconhecimento
from interface_gui import AplicacaoPrincipal
from relatorios import GeradorRelatorios


def criar_estrutura():
    """Cria estrutura de diretórios necessária"""
    diretorios = [
        Path("data"),
        Path("known_faces"),
        Path("logs"),
        Path("relatorios"),
    ]
    
    for diretorio in diretorios:
        diretorio.mkdir(exist_ok=True)


def main():
    """Função principal"""
    try:
        # Cria estrutura
        criar_estrutura()
        
        # Inicializa banco de dados
        db = DatabaseManager("data/funcionarios.db")
        
        # Inicializa reconhecimento
        reconhecimento = IntegracaoReconhecimento(db, "known_faces")
        
        # Inicializa gerador de relatórios
        gerador_relatorios = GeradorRelatorios(db)
        
        # Cria e executa aplicação
        app = AplicacaoPrincipal(db, reconhecimento, gerador_relatorios)
        app.mainloop()
    
    except (FileNotFoundError, ImportError, RuntimeError, OSError) as e:
        print(f"Erro ao iniciar aplicação: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
