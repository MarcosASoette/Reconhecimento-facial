"""
Script para limpar registros de teste do dia atual
Execute este arquivo para resetar as estatísticas do dia
"""

import sys
from pathlib import Path

# Adiciona o diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent))

from database import DatabaseManager

def main():
    print("=" * 50)
    print("LIMPEZA DE REGISTROS DO DIA")
    print("=" * 50)
    
    resposta = input("\nDeseja realmente limpar todos os registros de hoje? (s/n): ")
    
    if resposta.lower() == 's':
        db = DatabaseManager()
        
        # Mostra estatísticas antes
        stats_antes = db.obter_estatisticas()
        print(f"\nAntes da limpeza:")
        print(f"  - Acessos: {stats_antes['total_acessos']}")
        print(f"  - Tentativas negadas: {stats_antes['total_negadas']}")
        print(f"  - Funcionários presentes: {stats_antes['funcionarios_presentes']}")
        
        # Limpa
        db.limpar_acessos_do_dia()
        
        # Mostra estatísticas depois
        stats_depois = db.obter_estatisticas()
        print(f"\nDepois da limpeza:")
        print(f"  - Acessos: {stats_depois['total_acessos']}")
        print(f"  - Tentativas negadas: {stats_depois['total_negadas']}")
        print(f"  - Funcionários presentes: {stats_depois['funcionarios_presentes']}")
        
        print("\n✓ Limpeza concluída com sucesso!")
    else:
        print("\nOperação cancelada.")
    
    input("\nPressione Enter para sair...")

if __name__ == "__main__":
    main()
