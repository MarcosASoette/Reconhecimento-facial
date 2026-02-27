"""
Módulo de Banco de Dados
Gerencia as operações com SQLite para armazenar dados de funcionários e logs de acesso
"""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional


class DatabaseManager:
    """Gerenciador de banco de dados SQLite"""
    
    def __init__(self, db_path: str = "data/funcionarios.db"):
        """Inicializa o banco de dados"""
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.init_database()
    
    def get_connection(self):
        """Obtém conexão com o banco"""
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Cria as tabelas se não existirem"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Tabela de funcionários
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS funcionarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE,
                matricula TEXT NOT NULL UNIQUE,
                email TEXT,
                departamento TEXT,
                cargo TEXT,
                status TEXT DEFAULT 'ativo',
                data_cadastro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                foto_path TEXT
            )
        ''')
        
        # Tabela de registros de acesso
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS acessos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                funcionario_id INTEGER NOT NULL,
                tipo_acesso TEXT,
                data_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                confianca REAL,
                FOREIGN KEY (funcionario_id) REFERENCES funcionarios(id)
            )
        ''')
        
        # Tabela de tentativas não autorizadas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tentativas_negadas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                confianca REAL,
                motivo TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def cadastrar_funcionario(self, nome: str, matricula: str, email: str = "", 
                             departamento: str = "", cargo: str = "", 
                             foto_path: str = "") -> int:
        """Cadastra um novo funcionário"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO funcionarios (nome, matricula, email, departamento, cargo, foto_path)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (nome, matricula, email, departamento, cargo, foto_path))
            
            conn.commit()
            funcionario_id = cursor.lastrowid
            return funcionario_id
        except sqlite3.IntegrityError as e:
            raise ValueError(f"Erro ao cadastrar: {e}") from e
        finally:
            conn.close()
    
    def listar_funcionarios(self) -> List[Dict]:
        """Lista todos os funcionários ativos"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, nome, matricula, email, departamento, cargo, foto_path, status
            FROM funcionarios
            WHERE status = 'ativo'
            ORDER BY nome
        ''')
        
        colunas = [desc[0] for desc in cursor.description]
        funcionarios = [dict(zip(colunas, row)) for row in cursor.fetchall()]
        
        conn.close()
        return funcionarios
    
    def obter_funcionario(self, funcionario_id: int) -> Optional[Dict]:
        """Obtém dados de um funcionário específico"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM funcionarios WHERE id = ?', (funcionario_id,))
        row = cursor.fetchone()
        
        conn.close()
        
        if row:
            colunas = [desc[0] for desc in cursor.description]
            return dict(zip(colunas, row))
        return None
    
    def registrar_acesso(self, funcionario_id: int, tipo: str = "entrada", 
                        confianca: float = 1.0) -> bool:
        """Registra um acesso bem-sucedido"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO acessos (funcionario_id, tipo_acesso, confianca)
                VALUES (?, ?, ?)
            ''', (funcionario_id, tipo, confianca))
            
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Erro ao registrar acesso: {e}")
            return False
        finally:
            conn.close()
    
    def registrar_tentativa_negada(self, confianca: float = 0.0, motivo: str = "Pessoa desconhecida"):
        """Registra uma tentativa de acesso negada"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO tentativas_negadas (confianca, motivo)
                VALUES (?, ?)
            ''', (confianca, motivo))
            
            conn.commit()
        except sqlite3.Error as e:
            print(f"Erro ao registrar tentativa negada: {e}")
        finally:
            conn.close()
    
    def obter_acessos_do_dia(self, data: str = None) -> List[Dict]:
        """Obtém todos os acessos de um dia específico"""
        if data is None:
            data = datetime.now().strftime("%Y-%m-%d")
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT a.id, f.nome, f.matricula, a.tipo_acesso, a.data_hora, a.confianca
            FROM acessos a
            JOIN funcionarios f ON a.funcionario_id = f.id
            WHERE DATE(a.data_hora) = ?
            ORDER BY a.data_hora DESC
        ''', (data,))
        
        colunas = [desc[0] for desc in cursor.description]
        acessos = [dict(zip(colunas, row)) for row in cursor.fetchall()]
        
        conn.close()
        return acessos
    
    def obter_tentativas_negadas(self, data: str = None) -> List[Dict]:
        """Obtém tentativas de acesso negadas"""
        if data is None:
            data = datetime.now().strftime("%Y-%m-%d")
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, data_hora, confianca, motivo
            FROM tentativas_negadas
            WHERE DATE(data_hora) = ?
            ORDER BY data_hora DESC
        ''', (data,))
        
        colunas = [desc[0] for desc in cursor.description]
        tentativas = [dict(zip(colunas, row)) for row in cursor.fetchall()]
        
        conn.close()
        return tentativas
    
    def deletar_funcionario(self, funcionario_id: int) -> bool:
        """Marca um funcionário como inativo (soft delete)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('UPDATE funcionarios SET status = ? WHERE id = ?', ('inativo', funcionario_id))
            conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Erro ao deletar funcionário: {e}")
            return False
        finally:
            conn.close()
    
    def obter_estatisticas(self, data: str = None) -> Dict:
        """Obtém estatísticas de acessos do dia"""
        if data is None:
            data = datetime.now().strftime("%Y-%m-%d")
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Total de acessos
        cursor.execute('SELECT COUNT(*) FROM acessos WHERE DATE(data_hora) = ?', (data,))
        total_acessos = cursor.fetchone()[0]
        
        # Total de tentativas negadas
        cursor.execute('SELECT COUNT(*) FROM tentativas_negadas WHERE DATE(data_hora) = ?', (data,))
        total_negadas = cursor.fetchone()[0]
        
        # Funcionários que acessaram hoje
        cursor.execute('''
            SELECT COUNT(DISTINCT funcionario_id) FROM acessos WHERE DATE(data_hora) = ?
        ''', (data,))
        funcionarios_presentes = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total_acessos': total_acessos,
            'total_negadas': total_negadas,
            'funcionarios_presentes': funcionarios_presentes,
            'data': data
        }
    
    def limpar_acessos_do_dia(self, data: str = None):
        """Limpa todos os acessos e tentativas negadas do dia especificado (útil para testes)"""
        if data is None:
            data = datetime.now().strftime("%Y-%m-%d")
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM acessos WHERE DATE(data_hora) = ?', (data,))
        cursor.execute('DELETE FROM tentativas_negadas WHERE DATE(data_hora) = ?', (data,))
        
        conn.commit()
        conn.close()
        print(f"✓ Registros do dia {data} foram limpos")
