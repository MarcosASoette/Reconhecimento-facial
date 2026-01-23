"""
Módulo de Gerador de Relatórios
Cria relatórios em diferentes formatos
"""

from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List
import csv


class GeradorRelatorios:
    """Gera relatórios de acessos e presença"""
    
    def __init__(self, db_manager):
        """Inicializa gerador de relatórios"""
        self.db = db_manager
        self.dir_relatorios = Path("relatorios")
        self.dir_relatorios.mkdir(exist_ok=True)
    
    def gerar_relatorio_diario(self, data: str = None) -> str:
        """
        Gera relatório diário em CSV
        
        Args:
            data: Data no formato YYYY-MM-DD (padrão: hoje)
        
        Returns:
            Caminho do arquivo gerado
        """
        if data is None:
            data = datetime.now().strftime("%Y-%m-%d")
        
        # Nome do arquivo
        nome_arquivo = f"relatorio_acessos_{data}.csv"
        caminho = self.dir_relatorios / nome_arquivo
        
        # Obtém dados
        acessos = self.db.obter_acessos_do_dia(data)
        stats = self.db.obter_estatisticas(data)
        
        # Escreve CSV
        with open(caminho, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Cabeçalho com estatísticas
            writer.writerow(['RELATÓRIO DE ACESSOS', data])
            writer.writerow([])
            writer.writerow(['ESTATÍSTICAS'])
            writer.writerow(['Total de acessos:', stats['total_acessos']])
            writer.writerow(['Funcionários presentes:', stats['funcionarios_presentes']])
            writer.writerow(['Tentativas negadas:', stats['total_negadas']])
            writer.writerow([])
            
            # Cabeçalho da tabela
            writer.writerow(['Nome', 'Matrícula', 'Tipo de Acesso', 'Horário', 'Confiança'])
            
            # Dados
            for acesso in acessos:
                writer.writerow([
                    acesso['nome'],
                    acesso['matricula'],
                    acesso['tipo_acesso'],
                    acesso['data_hora'],
                    f"{acesso['confianca']:.2%}"
                ])
        
        return str(caminho)
    
    def gerar_relatorio_presenca_mensal(self, ano: int = None, mes: int = None) -> str:
        """
        Gera relatório de presença mensal
        
        Returns:
            Caminho do arquivo gerado
        """
        if ano is None or mes is None:
            hoje = datetime.now()
            ano = hoje.year
            mes = hoje.month
        
        nome_arquivo = f"relatorio_presenca_{ano}_{mes:02d}.csv"
        caminho = self.dir_relatorios / nome_arquivo
        
        funcionarios = self.db.listar_funcionarios()
        
        with open(caminho, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            # Cabeçalho
            writer.writerow(['RELATÓRIO DE PRESENÇA MENSAL', f'{ano}-{mes:02d}'])
            writer.writerow([])
            writer.writerow(['Nome', 'Matrícula', 'Departamento', 'Dias Presentes', 'Taxa de Presença'])
            
            # Processa cada funcionário
            for func in funcionarios:
                # Conta dias presentes neste mês
                dias_presentes = self._contar_dias_presentes(func['id'], ano, mes)
                dias_uteis = self._contar_dias_uteis(ano, mes)
                taxa = (dias_presentes / dias_uteis * 100) if dias_uteis > 0 else 0
                
                writer.writerow([
                    func['nome'],
                    func['matricula'],
                    func['departamento'],
                    dias_presentes,
                    f"{taxa:.1f}%"
                ])
        
        return str(caminho)
    
    def _contar_dias_presentes(self, funcionario_id: int, ano: int, mes: int) -> int:
        """Conta quantos dias o funcionário registrou acesso no mês"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Primeiro dia do mês
        primeiro_dia = f"{ano}-{mes:02d}-01"
        
        # Último dia do mês (próximo mês menos 1 dia)
        if mes == 12:
            ultimo_dia = f"{ano+1}-01-01"
        else:
            ultimo_dia = f"{ano}-{mes+1:02d}-01"
        
        cursor.execute('''
            SELECT COUNT(DISTINCT DATE(data_hora))
            FROM acessos
            WHERE funcionario_id = ?
            AND DATE(data_hora) >= ?
            AND DATE(data_hora) < ?
        ''', (funcionario_id, primeiro_dia, ultimo_dia))
        
        dias = cursor.fetchone()[0]
        conn.close()
        
        return dias
    
    def _contar_dias_uteis(self, ano: int, mes: int) -> int:
        """Conta dias úteis (seg-sex) no mês"""
        from calendar import monthrange, weekday
        
        _, num_dias = monthrange(ano, mes)
        dias_uteis = 0
        
        for dia in range(1, num_dias + 1):
            data = datetime(ano, mes, dia)
            # 0-4 = seg-sex, 5-6 = sab-dom
            if weekday(ano, mes, dia) < 5:
                dias_uteis += 1
        
        return dias_uteis
    
    def gerar_relatorio_html(self, data: str = None) -> str:
        """
        Gera relatório em formato HTML
        
        Returns:
            Caminho do arquivo gerado
        """
        if data is None:
            data = datetime.now().strftime("%Y-%m-%d")
        
        nome_arquivo = f"relatorio_acessos_{data}.html"
        caminho = self.dir_relatorios / nome_arquivo
        
        acessos = self.db.obter_acessos_do_dia(data)
        stats = self.db.obter_estatisticas(data)
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Relatório de Acessos - {data}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                h1 {{ color: #333; }}
                .stats {{ background: #f0f0f0; padding: 15px; border-radius: 5px; margin: 20px 0; }}
                table {{ border-collapse: collapse; width: 100%; margin-top: 20px; }}
                th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
                th {{ background-color: #4CAF50; color: white; }}
                tr:nth-child(even) {{ background-color: #f9f9f9; }}
            </style>
        </head>
        <body>
            <h1>Relatório de Acessos</h1>
            <p>Data: {data}</p>
            
            <div class="stats">
                <h2>Estatísticas</h2>
                <p><strong>Total de acessos:</strong> {stats['total_acessos']}</p>
                <p><strong>Funcionários presentes:</strong> {stats['funcionarios_presentes']}</p>
                <p><strong>Tentativas negadas:</strong> {stats['total_negadas']}</p>
            </div>
            
            <h2>Registros de Acessos</h2>
            <table>
                <tr>
                    <th>Nome</th>
                    <th>Matrícula</th>
                    <th>Tipo</th>
                    <th>Horário</th>
                    <th>Confiança</th>
                </tr>
        """
        
        for acesso in acessos:
            html += f"""
                <tr>
                    <td>{acesso['nome']}</td>
                    <td>{acesso['matricula']}</td>
                    <td>{acesso['tipo_acesso']}</td>
                    <td>{acesso['data_hora']}</td>
                    <td>{acesso['confianca']:.2%}</td>
                </tr>
            """
        
        html += """
            </table>
        </body>
        </html>
        """
        
        with open(caminho, 'w', encoding='utf-8') as f:
            f.write(html)
        
        return str(caminho)
