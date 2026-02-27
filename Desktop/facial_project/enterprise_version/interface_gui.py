"""
Interface Gráfica com Tkinter
Sistema de Reconhecimento Facial com Interface Profissional
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import cv2
from PIL import Image, ImageTk
import threading
from datetime import datetime
import time


class JanelaReconhecimento(tk.Toplevel):
    """Janela de reconhecimento facial em tempo real"""
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.title("Reconhecimento Facial em Tempo Real")
        self.geometry("800x600")
        
        self.rodando = False
        self.camera = None
        self.frame_lock = threading.Lock()
        self.latest_frame = None
        self.latest_results = []
        self.ui_job = None
        
        # Cache de reconhecimentos para suavizar porcentagem
        self.cache_reconhecimentos = {}  # {nome: [confiancas]}
        self.tamanho_cache = 5  # Últimos 5 valores para média
        
        self.setup_ui()
        
        # Garante que a câmera seja liberada ao fechar a janela
        self.protocol("WM_DELETE_WINDOW", self.fechar_janela)
    
    def setup_ui(self):
        """Configura a interface"""
        # Frame principal
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Label para video
        self.video_label = ttk.Label(main_frame)
        self.video_label.pack(fill=tk.BOTH, expand=True)
        
        # Frame de controles
        controls_frame = ttk.Frame(main_frame)
        controls_frame.pack(fill=tk.X, pady=10)
        
        self.btn_iniciar = ttk.Button(controls_frame, text="Iniciar Câmera", 
                                     command=self.iniciar_camera)
        self.btn_iniciar.pack(side=tk.LEFT, padx=5)
        
        self.btn_parar = ttk.Button(controls_frame, text="Parar", 
                                   command=self.parar_camera, state=tk.DISABLED)
        self.btn_parar.pack(side=tk.LEFT, padx=5)
        
        # Frame de informações
        info_frame = ttk.LabelFrame(main_frame, text="Últimos Reconhecimentos")
        info_frame.pack(fill=tk.X, pady=10)
        
        # Treeview para histórico
        self.tree = ttk.Treeview(info_frame, columns=('Nome', 'Confiança', 'Hora'),
                                height=5, show='headings')
        self.tree.column('Nome', width=200)
        self.tree.column('Confiança', width=100)
        self.tree.column('Hora', width=100)
        
        self.tree.heading('Nome', text='Nome')
        self.tree.heading('Confiança', text='Confiança')
        self.tree.heading('Hora', text='Hora')
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(info_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.config(yscrollcommand=scrollbar.set)
    
    def iniciar_camera(self):
        """Inicia a captura da câmera"""
        try:
            if self.rodando:
                return
            self.rodando = True
            self.btn_iniciar.config(state=tk.DISABLED)
            self.btn_parar.config(state=tk.NORMAL)
            
            # Inicia thread de captura imediatamente
            threading.Thread(target=self.captura_loop, daemon=True).start()
            self._agendar_ui_update()
        except (RuntimeError, ValueError) as e:
            messagebox.showerror("Erro", f"Erro ao iniciar câmera: {e}")
            self.rodando = False
            self.btn_iniciar.config(state=tk.NORMAL)
            self.btn_parar.config(state=tk.DISABLED)

    def _agendar_ui_update(self):
        """Atualiza UI no thread principal para evitar piscar"""
        if not self.rodando:
            return

        frame = None
        resultados = []
        with self.frame_lock:
            if self.latest_frame is not None:
                frame = self.latest_frame.copy()
            if self.latest_results:
                resultados = self.latest_results[:]
                self.latest_results.clear()

        if frame is not None:
            try:
                frame_pequeno = cv2.resize(frame, (640, 480))
                frame_rgb = cv2.cvtColor(frame_pequeno, cv2.COLOR_BGR2RGB)
                imagem_pil = Image.fromarray(frame_rgb)
                imagem_tk = ImageTk.PhotoImage(imagem_pil)
                self.video_label.imgtk = imagem_tk
                self.video_label.config(image=imagem_tk, text="")
            except (RuntimeError, ValueError):
                pass

        if resultados:
            for resultado in resultados:
                nome = resultado.nome
                confianca = resultado.confianca

                if nome not in self.cache_reconhecimentos:
                    self.cache_reconhecimentos[nome] = []
                self.cache_reconhecimentos[nome].append(confianca)
                if len(self.cache_reconhecimentos[nome]) > self.tamanho_cache:
                    self.cache_reconhecimentos[nome].pop(0)

                confianca_suavizada = sum(self.cache_reconhecimentos[nome]) / len(self.cache_reconhecimentos[nome])

                items = self.tree.get_children()
                if not items or self.tree.item(items[0])['values'][0] != nome:
                    self.tree.insert('', 0, values=(
                        nome,
                        f"{confianca_suavizada:.0%}",
                        datetime.now().strftime("%H:%M:%S")
                    ))
                    items = self.tree.get_children()
                    while len(items) > 10:
                        self.tree.delete(items[-1])
                        items = self.tree.get_children()

        self.ui_job = self.after(25, self._agendar_ui_update)
    
    def captura_loop(self):
        """Loop principal de captura"""
        # Inicializa câmera na thread para não travar a UI
        self.camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not self.camera.isOpened():
            self.camera = cv2.VideoCapture(0)
        
        if not self.camera.isOpened():
            self.rodando = False
            self.after(0, lambda: messagebox.showerror("Erro", "Não foi possível abrir a câmera!"))
            self.after(0, lambda: self.btn_iniciar.config(state=tk.NORMAL))
            self.after(0, lambda: self.btn_parar.config(state=tk.DISABLED))
            return
        
        # Otimiza câmera
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        
        frame_count = 0
        frame_display = None
        
        while self.rodando and self.camera:
            ret, frame = self.camera.read()
            
            if not ret:
                break
            
            # Processa reconhecimento apenas a cada 3 frames
            if frame_count % 3 == 0:
                try:
                    frame_processado, resultados = self.app.reconhecimento.processar_frame_e_registrar(frame)
                    frame_display = frame_processado
                    with self.frame_lock:
                        self.latest_results.extend(resultados)
                except (RuntimeError, ValueError) as e:
                    print(f"Erro no processamento: {e}")
                    frame_display = frame
            else:
                # Usa frame sem processamento para manter fluidez
                frame_display = frame if frame_display is None else frame_display
            
            frame_count += 1

            with self.frame_lock:
                self.latest_frame = frame_display

            time.sleep(0.005)
    
    def parar_camera(self):
        """Para a câmera"""
        self.rodando = False
        if self.camera:
            self.camera.release()
            self.camera = None
        if self.ui_job:
            try:
                self.after_cancel(self.ui_job)
            except RuntimeError:
                pass
            self.ui_job = None
        
        self.btn_iniciar.config(state=tk.NORMAL)
        self.btn_parar.config(state=tk.DISABLED)
    
    def fechar_janela(self):
        """Fecha a janela liberando recursos"""
        self.parar_camera()
        self.destroy()


class JanelaCadastro(tk.Toplevel):
    """Janela de cadastro de funcionários"""
    
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.title("Cadastro de Funcionário")
        self.geometry("650x700")
        self.resizable(True, True)
        
        self.camera = None
        self.frame_capturado = None
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configura a interface"""
        # Canvas e Scrollbar para permitir rolagem
        canvas = tk.Canvas(self)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        
        # Frame principal dentro do canvas
        main_frame = ttk.Frame(canvas, padding="20")
        
        # Configuração do canvas
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Adiciona o frame ao canvas
        canvas_frame = canvas.create_window((0, 0), window=main_frame, anchor="nw")
        
        def configure_scroll(_event):
            canvas.configure(scrollregion=canvas.bbox("all"))
            # Atualiza a largura do frame para preencher o canvas
            canvas.itemconfig(canvas_frame, width=canvas.winfo_width())
        
        main_frame.bind("<Configure>", configure_scroll)
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(canvas_frame, width=e.width))
        
        # Configuração do grid
        main_frame.grid_columnconfigure(1, weight=1)
        
        # Campo: Nome
        ttk.Label(main_frame, text="Nome:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.entry_nome = ttk.Entry(main_frame, width=30)
        self.entry_nome.grid(row=0, column=1, sticky=tk.EW, pady=5)
        
        # Campo: Matrícula
        ttk.Label(main_frame, text="Matrícula:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.entry_matricula = ttk.Entry(main_frame, width=30)
        self.entry_matricula.grid(row=1, column=1, sticky=tk.EW, pady=5)
        
        # Campo: Email
        ttk.Label(main_frame, text="Email:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.entry_email = ttk.Entry(main_frame, width=30)
        self.entry_email.grid(row=2, column=1, sticky=tk.EW, pady=5)
        
        # Campo: Departamento
        ttk.Label(main_frame, text="Departamento:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.entry_depto = ttk.Entry(main_frame, width=30)
        self.entry_depto.grid(row=3, column=1, sticky=tk.EW, pady=5)
        
        # Campo: Cargo
        ttk.Label(main_frame, text="Cargo:").grid(row=4, column=0, sticky=tk.W, pady=5)
        self.entry_cargo = ttk.Entry(main_frame, width=30)
        self.entry_cargo.grid(row=4, column=1, sticky=tk.EW, pady=5)
        
        # Frame de foto
        foto_frame = ttk.LabelFrame(main_frame, text="Foto do Rosto", padding="10")
        foto_frame.grid(row=5, column=0, columnspan=2, sticky=tk.EW, pady=10)
        
        # Label para preview (usar tk.Label ao invés de ttk.Label para suportar height)
        self.foto_label = tk.Label(foto_frame, text="Nenhuma foto capturada", 
                                   relief=tk.SUNKEN, width=30, height=4, bg='lightgray')
        self.foto_label.pack(fill=tk.X, expand=False)
        
        # Botões de foto
        botoes_frame = ttk.Frame(foto_frame)
        botoes_frame.pack(fill=tk.X, pady=5)
        
        ttk.Button(botoes_frame, text="Capturar da Câmera", 
                  command=self.capturar_foto).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(botoes_frame, text="Selecionar Arquivo", 
                  command=self.selecionar_arquivo).pack(side=tk.LEFT, padx=5)
        
        # Separador
        ttk.Separator(main_frame, orient='horizontal').grid(row=6, column=0, columnspan=2, sticky=tk.EW, pady=10)
        
        # Botões de ação (OK e Cancelar) - centralizados
        botoes_acao = ttk.Frame(main_frame)
        botoes_acao.grid(row=7, column=0, columnspan=2, sticky=tk.EW, pady=20)
        
        # Centraliza os botões
        botoes_acao.grid_columnconfigure(0, weight=1)
        botoes_acao.grid_columnconfigure(3, weight=1)
        
        ttk.Button(botoes_acao, text="✓ Confirmar Cadastro", 
                  command=self.cadastrar, width=22).grid(row=0, column=1, padx=5)
        
        ttk.Button(botoes_acao, text="✗ Cancelar", 
                  command=self.destroy, width=22).grid(row=0, column=2, padx=5)
    
    def capturar_foto(self):
        """Captura foto da câmera"""
        janela_captura = tk.Toplevel(self)
        janela_captura.title("Capturar Foto")
        janela_captura.geometry("400x400")
        
        label_video = ttk.Label(janela_captura)
        label_video.pack(fill=tk.BOTH, expand=True)
        
        self.camera = cv2.VideoCapture(0)
        
        def captura_loop():
            ret, frame = self.camera.read()
            if ret:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                imagem_pil = Image.fromarray(frame_rgb)
                imagem_tk = ImageTk.PhotoImage(imagem_pil)
                
                label_video.imgtk = imagem_tk
                label_video.config(image=imagem_tk)
                label_video.after(30, captura_loop)
        
        def tirar_foto():
            ret, frame = self.camera.read()
            if ret:
                self.frame_capturado = frame
                self.camera.release()
                janela_captura.destroy()
                
                # Mostra preview
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                imagem_pil = Image.fromarray(frame_rgb)
                imagem_pil.thumbnail((200, 200))
                imagem_tk = ImageTk.PhotoImage(imagem_pil)
                
                self.foto_label.imgtk = imagem_tk
                self.foto_label.config(image=imagem_tk, text="")
        
        captura_loop()
        
        ttk.Button(janela_captura, text="Tirar Foto", command=tirar_foto).pack(pady=10)
    
    def selecionar_arquivo(self):
        """Seleciona arquivo de foto"""
        arquivo = filedialog.askopenfilename(
            filetypes=[("Imagens", "*.png *.jpg *.jpeg"), ("Todos", "*.*")]
        )
        
        if arquivo:
            frame = cv2.imread(arquivo)
            self.frame_capturado = frame
            
            # Mostra preview
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            imagem_pil = Image.fromarray(frame_rgb)
            imagem_pil.thumbnail((200, 200))
            imagem_tk = ImageTk.PhotoImage(imagem_pil)
            
            self.foto_label.imgtk = imagem_tk
            self.foto_label.config(image=imagem_tk, text="")
    
    def cadastrar(self):
        """Cadastra o funcionário"""
        nome = self.entry_nome.get().strip()
        matricula = self.entry_matricula.get().strip()
        
        if not nome or not matricula:
            messagebox.showerror("Erro", "Nome e matrícula são obrigatórios!")
            return
        
        if self.frame_capturado is None:
            messagebox.showerror("Erro", "Capture ou selecione uma foto!")
            return
        
        try:
            # Captura a foto
            foto_path = self.app.reconhecimento.capturar_foto_funcionario(
                nome, self.frame_capturado
            )
            
            # Cadastra no banco
            self.app.db.cadastrar_funcionario(
                nome=nome,
                matricula=matricula,
                email=self.entry_email.get().strip(),
                departamento=self.entry_depto.get().strip(),
                cargo=self.entry_cargo.get().strip(),
                foto_path=foto_path
            )
            
            messagebox.showinfo("Sucesso", f"Funcionário {nome} cadastrado com sucesso!")
            self.destroy()
        
        except (ValueError, RuntimeError) as e:
            messagebox.showerror("Erro", f"Erro ao cadastrar: {e}")


class AplicacaoPrincipal(tk.Tk):
    """Aplicação principal"""
    
    def __init__(self, db, reconhecimento, gerador_relatorios):
        super().__init__()
        self.title("Sistema de Reconhecimento Facial - Versão Empresarial")
        self.geometry("900x600")
        
        self.db = db
        self.reconhecimento = reconhecimento
        self.gerador_relatorios = gerador_relatorios
        
        self.setup_ui()
    
    def setup_ui(self):
        """Configura a interface principal"""
        # Style
        style = ttk.Style()
        style.theme_use('clam')
        
        # Frame superior com logo/título
        header_frame = ttk.Frame(self)
        header_frame.pack(fill=tk.X, padx=20, pady=20)
        
        ttk.Label(header_frame, text="🔐 Sistema de Controle de Acesso", 
                 font=("Arial", 18, "bold")).pack()
        ttk.Label(header_frame, text="Reconhecimento Facial com IA",
                 font=("Arial", 12)).pack()
        
        # Frame principal
        main_frame = ttk.Frame(self, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Grid de botões principais
        ttk.Label(main_frame, text="Selecione uma opção:", 
                 font=("Arial", 12, "bold")).grid(row=0, column=0, columnspan=2, pady=10)
        
        # Botão: Reconhecimento em tempo real
        btn_reconhecimento = ttk.Button(
            main_frame, text="🎥 Reconhecimento em Tempo Real",
            command=self.abrir_reconhecimento
        )
        btn_reconhecimento.grid(row=1, column=0, sticky=tk.EW, padx=5, pady=10)
        
        # Botão: Cadastrar funcionário
        btn_cadastro = ttk.Button(
            main_frame, text="👤 Cadastrar Funcionário",
            command=self.abrir_cadastro
        )
        btn_cadastro.grid(row=1, column=1, sticky=tk.EW, padx=5, pady=10)
        
        # Botão: Ver relatórios
        btn_relatorios = ttk.Button(
            main_frame, text="📊 Relatórios",
            command=self.abrir_relatorios
        )
        btn_relatorios.grid(row=2, column=0, sticky=tk.EW, padx=5, pady=10)
        
        # Botão: Gerenciar funcionários
        btn_funcionarios = ttk.Button(
            main_frame, text="👥 Gerenciar Funcionários",
            command=self.abrir_funcionarios
        )
        btn_funcionarios.grid(row=2, column=1, sticky=tk.EW, padx=5, pady=10)
        
        # Frame de informações
        info_frame = ttk.LabelFrame(main_frame, text="Estatísticas do Dia", padding="10")
        info_frame.grid(row=3, column=0, columnspan=2, sticky=tk.EW, pady=20)
        
        self.label_stats = ttk.Label(info_frame, text="")
        self.label_stats.pack()
        
        self.atualizar_stats()
    
    def atualizar_stats(self):
        """Atualiza estatísticas"""
        stats = self.db.obter_estatisticas()
        texto = (
            f"Acessos hoje: {stats['total_acessos']} | "
            f"Funcionários presentes: {stats['funcionarios_presentes']} | "
            f"Tentativas negadas: {stats['total_negadas']}"
        )
        self.label_stats.config(text=texto)
    
    def abrir_reconhecimento(self):
        """Abre janela de reconhecimento"""
        JanelaReconhecimento(self, self)
    
    def abrir_cadastro(self):
        """Abre janela de cadastro"""
        JanelaCadastro(self, self)
    
    def abrir_relatorios(self):
        """Abre janela de relatórios"""
        janela = tk.Toplevel(self)
        janela.title("Relatórios")
        janela.geometry("800x600")
        
        # Frame de opções
        opcoes_frame = ttk.Frame(janela, padding="10")
        opcoes_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(opcoes_frame, text="Exportar CSV", 
                  command=self._exportar_csv).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(opcoes_frame, text="Exportar HTML", 
                  command=self._exportar_html).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(opcoes_frame, text="Relatório Mensal", 
                  command=self._exportar_mensal).pack(side=tk.LEFT, padx=5)
        
        # Treeview para acessos
        tree = ttk.Treeview(janela, columns=('Nome', 'Matrícula', 'Tipo', 'Hora', 'Confiança'),
                           height=20, show='headings')
        tree.column('Nome', width=150)
        tree.column('Matrícula', width=100)
        tree.column('Tipo', width=80)
        tree.column('Hora', width=100)
        tree.column('Confiança', width=100)
        
        tree.heading('Nome', text='Nome')
        tree.heading('Matrícula', text='Matrícula')
        tree.heading('Tipo', text='Tipo')
        tree.heading('Hora', text='Hora')
        tree.heading('Confiança', text='Confiança')
        
        # Carrega dados
        acessos = self.db.obter_acessos_do_dia()
        for acesso in acessos:
            tree.insert('', tk.END, values=(
                acesso['nome'],
                acesso['matricula'],
                acesso['tipo_acesso'],
                acesso['data_hora'],
                f"{acesso['confianca']:.2%}"
            ))
        
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def _exportar_csv(self):
        """Exporta relatório em CSV"""
        try:
            caminho = self.gerador_relatorios.gerar_relatorio_diario()
            messagebox.showinfo("Sucesso", f"Relatório exportado: {caminho}")
        except (OSError, ValueError, RuntimeError) as e:
            messagebox.showerror("Erro", f"Erro ao gerar relatório: {e}")
    
    def _exportar_html(self):
        """Exporta relatório em HTML"""
        try:
            caminho = self.gerador_relatorios.gerar_relatorio_html()
            messagebox.showinfo("Sucesso", f"Relatório exportado: {caminho}")
        except (OSError, ValueError, RuntimeError) as e:
            messagebox.showerror("Erro", f"Erro ao gerar relatório: {e}")
    
    def _exportar_mensal(self):
        """Exporta relatório mensal"""
        try:
            caminho = self.gerador_relatorios.gerar_relatorio_presenca_mensal()
            messagebox.showinfo("Sucesso", f"Relatório mensal exportado: {caminho}")
        except (OSError, ValueError, RuntimeError) as e:
            messagebox.showerror("Erro", f"Erro ao gerar relatório: {e}")
    
    def abrir_funcionarios(self):
        """Abre janela de funcionários"""
        janela = tk.Toplevel(self)
        janela.title("Gerenciar Funcionários")
        janela.geometry("600x400")
        
        # Treeview
        tree = ttk.Treeview(janela, columns=('Nome', 'Matrícula', 'Depto', 'Cargo'),
                           height=20, show='headings')
        tree.column('Nome', width=150)
        tree.column('Matrícula', width=100)
        tree.column('Depto', width=150)
        tree.column('Cargo', width=100)
        
        tree.heading('Nome', text='Nome')
        tree.heading('Matrícula', text='Matrícula')
        tree.heading('Depto', text='Departamento')
        tree.heading('Cargo', text='Cargo')
        
        # Carrega dados
        funcionarios = self.db.listar_funcionarios()
        for func in funcionarios:
            tree.insert('', tk.END, values=(
                func['nome'],
                func['matricula'],
                func['departamento'],
                func['cargo']
            ))
        
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
