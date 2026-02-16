import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox, Toplevel, filedialog
import database as db
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
import os
import calendar
import pandas as pd
from datetime import datetime
from dateutil.relativedelta import relativedelta

# =============================================================================
# CLASSE PRINCIPAL DA APLICAÇÃO RH BESTFORK PRO
# =============================================================================
class RHBestFork(tb.Window):
    def __init__(self):
        super().__init__(themename="flatly")
        self.title("RH BestFork PRO | Gestão de Ponto 2026")
        self.geometry("1450x850")
        
        self.editing_id = None 
        self.ajustar_banco_dados() 
        
        self.withdraw()
        self.fazer_login()
        
        self.custom_style = tb.Style()
        self.custom_style.configure("Treeview", font=("Helvetica", 10, "bold"))
        
        # Frame Principal
        self.main_layout = tb.Frame(self)
        self.main_layout.pack(fill=BOTH, expand=True)

        # Sidebar com prioridade
        self.sidebar_ui()

        # Frame de Conteúdo (Direita)
        self.container = tb.Frame(self.main_layout)
        self.container.pack(side=RIGHT, fill=BOTH, expand=True)

        self.meses_lista = [
            "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
            "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
        ]

    def ajustar_banco_dados(self):
        db.init_db()
        colunas_func = [info[1] for info in db.db_get("PRAGMA table_info(funcionarios)")]
        if "telefone" not in colunas_func:
            db.db_execute("ALTER TABLE funcionarios ADD COLUMN telefone TEXT")
        if "data_admissao" not in colunas_func:
            db.db_execute("ALTER TABLE funcionarios ADD COLUMN data_admissao TEXT")
        if "nome_fantasia_func" not in colunas_func:
            db.db_execute("ALTER TABLE funcionarios ADD COLUMN nome_fantasia_func TEXT")
        if "cnpj_func" not in colunas_func:
            db.db_execute("ALTER TABLE funcionarios ADD COLUMN cnpj_func TEXT")
        if "ativo" not in colunas_func:
            db.db_execute("ALTER TABLE funcionarios ADD COLUMN ativo INTEGER DEFAULT 1")
        
        colunas_emp = [info[1] for info in db.db_get("PRAGMA table_info(empresas)")]
        if "nome_fantasia" not in colunas_emp:
            db.db_execute("ALTER TABLE empresas ADD COLUMN nome_fantasia TEXT")
        if "cnpj" not in colunas_emp:
            db.db_execute("ALTER TABLE empresas ADD COLUMN cnpj TEXT")

    def fazer_login(self):
        self.login_win = Toplevel(self)
        self.login_win.title("Login - RH BestFork")
        self.login_win.geometry("400x450")
        self.login_win.resizable(False, False)
        self.login_win.protocol("WM_DELETE_WINDOW", self.quit)
        
        tb.Label(self.login_win, text="RH BESTFORK", font=("Helvetica", 18, "bold"), bootstyle="primary").pack(pady=30)
        
        tb.Label(self.login_win, text="Usuário:").pack(anchor=W, padx=50)
        self.user_ent = tb.Entry(self.login_win); self.user_ent.pack(fill=X, padx=50, pady=5)
        self.user_ent.insert(0, "admin")
        
        tb.Label(self.login_win, text="Senha:").pack(anchor=W, padx=50)
        self.pass_ent = tb.Entry(self.login_win, show="*"); self.pass_ent.pack(fill=X, padx=50, pady=5)
        self.pass_ent.insert(0, "1234")

        def validar_login(event=None):
            if self.user_ent.get() == "admin" and self.pass_ent.get() == "1234":
                self.login_win.destroy()
                self.deiconify()
                self.view_dashboard()
            else:
                messagebox.showerror("Erro de Acesso", "Usuário ou Senha incorretos!", parent=self.login_win)

        tb.Button(self.login_win, text="ENTRAR NO SISTEMA", bootstyle="primary", command=validar_login).pack(pady=30, fill=X, padx=50)
        self.login_win.bind('<Return>', validar_login)

    def sidebar_ui(self):
        self.sidebar = tb.Frame(self.main_layout, bootstyle="dark", width=280)
        self.sidebar.pack(side=LEFT, fill=Y)
        self.sidebar.pack_propagate(False)

        tb.Label(self.sidebar, text="RH BESTFORK", font=("Helvetica", 16, "bold"), bootstyle="inverse-dark").pack(pady=30)
        
        menus = [
            ("🏠  HOME", self.view_dashboard),
            ("🏢  EMPRESAS", self.view_empresas),
            ("📁  SETORES", self.view_setores),
            ("💼  FUNÇÕES", self.view_funcoes),
            ("👥  FUNCIONÁRIOS", self.view_funcionarios),
            ("🚫  DESLIGADOS", self.view_desligados),
            ("📄  FOLHAS DE PONTO", self.view_folhas_ponto)
        ]

        for texto, comando in menus:
            btn = tb.Button(self.sidebar, text=texto, bootstyle="link-inverse", 
                          command=comando, cursor="hand2")
            btn.pack(fill=X, padx=20, pady=8)
        
        tb.Label(self.sidebar, text="v 2.0.26 PRO", font=("Helvetica", 9), 
                 bootstyle="inverse-dark").pack(side=BOTTOM, pady=20)

    def view_dashboard(self):
        for widget in self.container.winfo_children(): widget.destroy()
        f_topo = tb.Frame(self.container, padding=20); f_topo.pack(fill=X)
        tb.Label(f_topo, text="DASHBOARD E CONSULTA RÁPIDA", font=("Helvetica", 16, "bold")).pack(pady=5)
        
        f_cards = tb.Frame(f_topo); f_cards.pack(fill=X, pady=10)
        
        status = [
            ("primary", "Empresas", "SELECT COUNT(*) FROM empresas"), 
            ("success", "Setores", "SELECT COUNT(*) FROM setores"), 
            ("info", "Ativos", "SELECT COUNT(*) FROM funcionarios WHERE ativo=1")
        ]
        
        for i, (estilo, tit, query) in enumerate(status):
            res = db.db_get(query); count = res[0][0] if res else 0
            card = tb.Frame(f_cards, padding=20, bootstyle=estilo); card.grid(row=0, column=i, padx=5, sticky="nsew")
            f_cards.columnconfigure(i, weight=1)
            tb.Label(card, text=count, font=("Helvetica", 24, "bold"), bootstyle=f"{estilo}-inverse").pack(anchor=W)
            tb.Label(card, text=tit, font=("Helvetica", 10, "bold"), bootstyle=f"{estilo}-inverse").pack(anchor=W)
        
        self.card_tempo = tb.Frame(f_cards, padding=20, bootstyle="warning"); self.card_tempo.grid(row=0, column=3, padx=5, sticky="nsew")
        f_cards.columnconfigure(3, weight=1)
        self.lbl_card_tempo_valor = tb.Label(self.card_tempo, text="00 anos / 00 mêses", font=("Helvetica", 20, "bold"), bootstyle="warning-inverse")
        self.lbl_card_tempo_valor.pack(anchor=W)
        tb.Label(self.card_tempo, text="Tempo de Casa", font=("Helvetica", 10, "bold"), bootstyle="warning-inverse").pack(anchor=W)

        f_busca = tb.Frame(f_topo); f_busca.pack(fill=X, pady=20)
        tb.Label(f_busca, text="Buscar Funcionário Ativo:").pack(side=LEFT, padx=5)
        self.ent_busca_dash = tb.Entry(f_busca, width=40); self.ent_busca_dash.pack(side=LEFT, padx=5)
        self.ent_busca_dash.bind("<KeyRelease>", self.filtrar_dash)
        
        f_tab = tb.Frame(self.container, padding=(20, 0, 20, 20)); f_tab.pack(fill=BOTH, expand=True)
        cols = ("MATRICULA", "NOME COMPLETO", "CPF", "EMPRESA", "SETOR", "FUNÇÃO")
        self.tree_dash = tb.Treeview(f_tab, columns=cols, show="headings", bootstyle="info")
        
        # ALINHAMENTO REFINADO - TÍTULO E LISTA À ESQUERDA (ANCHOR=W)
        self.tree_dash.heading("MATRICULA", text="MATRICULA", anchor=CENTER)
        self.tree_dash.column("MATRICULA", width=100, anchor=CENTER)
        
        self.tree_dash.heading("NOME COMPLETO", text="NOME COMPLETO", anchor=W)
        self.tree_dash.column("NOME COMPLETO", width=280, anchor=W)
        
        self.tree_dash.heading("CPF", text="CPF", anchor=W)
        self.tree_dash.column("CPF", width=130, anchor=W)
        
        self.tree_dash.heading("EMPRESA", text="EMPRESA", anchor=W)
        self.tree_dash.column("EMPRESA", width=200, anchor=W)
        
        self.tree_dash.heading("SETOR", text="SETOR", anchor=W)
        self.tree_dash.column("SETOR", width=150, anchor=W)
        
        self.tree_dash.heading("FUNÇÃO", text="FUNÇÃO", anchor=W)
        self.tree_dash.column("FUNÇÃO", width=150, anchor=W)

        self.tree_dash.pack(fill=BOTH, expand=True); self.tree_dash.bind("<<TreeviewSelect>>", self.on_dash_select)
        self.filtrar_dash()

    def filtrar_dash(self, event=None):
        busca = self.ent_busca_dash.get().upper()
        for item in self.tree_dash.get_children(): self.tree_dash.delete(item)
        query = "SELECT f.matricula, f.nome, f.cpf, e.nome, s.nome, fu.nome, IFNULL(f.data_admissao, '-') FROM funcionarios f JOIN empresas e ON f.empresa_id = e.id JOIN setores s ON f.setor_id = s.id JOIN funcoes fu ON f.funcao_id = fu.id WHERE (f.nome LIKE ? OR f.cpf LIKE ?) AND f.ativo=1 ORDER BY f.nome ASC"
        for r in db.db_get(query, (f'%{busca}%', f'%{busca}%')):
            self.tree_dash.insert("", END, values=r[:6])

    def on_dash_select(self, event):
        sel = self.tree_dash.selection()
        if not sel: return
        mat = self.tree_dash.item(sel)['values'][0]
        res = db.db_get("SELECT data_admissao FROM funcionarios WHERE matricula = ?", (f"{mat:03d}" if isinstance(mat, int) else mat,))
        if res and res[0][0]:
            try:
                data_adm = datetime.strptime(res[0][0], "%d/%m/%Y")
                diff = relativedelta(datetime.now(), data_adm)
                self.lbl_card_tempo_valor.config(text=f"{diff.years:02d} anos / {diff.months:02d} mêses")
            except: self.lbl_card_tempo_valor.config(text="Data Inválida")
        else: self.lbl_card_tempo_valor.config(text="Sem Data")

    def view_funcionarios(self):
        for widget in self.container.winfo_children(): widget.destroy()
        self.editing_id = None
        tb.Label(self.container, text="GESTÃO DE FUNCIONÁRIOS (ATIVOS)", font=("Helvetica", 16, "bold")).pack(pady=15)
        f_form = tb.Labelframe(self.container, text=" Dados do Funcionário ", padding=15); f_form.pack(fill=X, padx=20, pady=10)
        
        tb.Label(f_form, text="Nome Completo:").grid(row=0, column=0, sticky=W, padx=5)
        self.en_nome_f = tb.Entry(f_form, width=40); self.en_nome_f.grid(row=1, column=0, padx=5, pady=5)
        tb.Label(f_form, text="CPF:").grid(row=0, column=1, sticky=W, padx=5)
        self.var_cpf = tb.StringVar(); en_cpf = tb.Entry(f_form, textvariable=self.var_cpf); en_cpf.grid(row=1, column=1, padx=5, pady=5); en_cpf.bind("<KeyRelease>", self.formatar_cpf)
        tb.Label(f_form, text="Telefone:").grid(row=0, column=2, sticky=W, padx=5)
        self.var_tel = tb.StringVar(); en_tel = tb.Entry(f_form, textvariable=self.var_tel); en_tel.grid(row=1, column=2, padx=5, pady=5); en_tel.bind("<KeyRelease>", self.formatar_telefone)
        tb.Label(f_form, text="Empresa:").grid(row=2, column=0, sticky=W, padx=5)
        self.cb_emp_f = tb.Combobox(f_form, values=[e[1] for e in db.db_get("SELECT id, nome FROM empresas")], state="readonly", width=37); self.cb_emp_f.grid(row=3, column=0, padx=5, pady=5); self.cb_emp_f.bind("<<ComboboxSelected>>", lambda e: self.vincular_empresa_form())
        tb.Label(f_form, text="CNPJ Empresa:").grid(row=2, column=1, sticky=W, padx=5)
        self.var_cnpj_f = tb.StringVar(); tb.Entry(f_form, textvariable=self.var_cnpj_f, state="readonly", width=30).grid(row=3, column=1, padx=5)
        tb.Label(f_form, text="Nome Fantasia:").grid(row=2, column=2, sticky=W, padx=5)
        self.var_fant_f = tb.StringVar(); tb.Entry(f_form, textvariable=self.var_fant_f, state="readonly", width=30).grid(row=3, column=2, padx=5)
        tb.Label(f_form, text="Setor:").grid(row=4, column=0, sticky=W, padx=5)
        self.cb_set_f = tb.Combobox(f_form, values=[s[1] for s in db.db_get("SELECT id, nome FROM setores")], state="readonly", width=37); self.cb_set_f.grid(row=5, column=0, padx=5, pady=5)
        tb.Label(f_form, text="Função:").grid(row=4, column=1, sticky=W, padx=5)
        self.cb_fun_f = tb.Combobox(f_form, values=[fu[1] for fu in db.db_get("SELECT id, nome FROM funcoes")], state="readonly", width=28); self.cb_fun_f.grid(row=5, column=1, padx=5, pady=5)
        tb.Label(f_form, text="Admissão (DD/MM/AAAA):").grid(row=4, column=2, sticky=W, padx=5)
        self.var_adm = tb.StringVar(); en_adm = tb.Entry(f_form, textvariable=self.var_adm); en_adm.grid(row=5, column=2, padx=5, pady=5); en_adm.bind("<KeyRelease>", self.formatar_data)
        
        f_botoes_salvar = tb.Frame(f_form); f_botoes_salvar.grid(row=6, column=0, columnspan=3, pady=15)
        tb.Button(f_botoes_salvar, text="💾 SALVAR", bootstyle="success", command=self.salvar_funcionario, width=20).pack(side=LEFT, padx=5)
        tb.Button(f_botoes_salvar, text="🧹 LIMPAR", bootstyle="secondary", command=self.view_funcionarios, width=20).pack(side=LEFT, padx=5)
        
        f_lista_container = tb.Frame(self.container, padding=20); f_lista_container.pack(fill=BOTH, expand=True)
        
        f_acoes = tb.Frame(f_lista_container); f_acoes.pack(fill=X, pady=(0, 10))
        tb.Button(f_acoes, text="✏️ EDITAR SELECIONADO", bootstyle="warning", command=self.carregar_edicao_func).pack(side=LEFT, padx=5)
        tb.Button(f_acoes, text="❌ DESLIGAR FUNCIONÁRIO", bootstyle="danger", command=self.desligar_funcionario).pack(side=LEFT, padx=5)
        
        cols = ("ID", "MAT", "NOME", "CPF", "EMPRESA")
        self.tree_func = tb.Treeview(f_lista_container, columns=cols, show="headings", bootstyle="info", height=10)
        
        self.tree_func.heading("ID", text="ID", anchor=CENTER); self.tree_func.column("ID", width=50, anchor=CENTER)
        self.tree_func.heading("MAT", text="MAT", anchor=CENTER); self.tree_func.column("MAT", width=70, anchor=CENTER)
        self.tree_func.heading("NOME", text="NOME COMPLETO", anchor=W); self.tree_func.column("NOME", width=380, anchor=W)
        self.tree_func.heading("CPF", text="CPF", anchor=W); self.tree_func.column("CPF", width=140, anchor=W)
        self.tree_func.heading("EMPRESA", text="EMPRESA", anchor=W); self.tree_func.column("EMPRESA", width=250, anchor=W)
        
        self.tree_func.pack(fill=BOTH, expand=True)
        for r in db.db_get("SELECT f.id, f.matricula, f.nome, f.cpf, e.nome FROM funcionarios f JOIN empresas e ON f.empresa_id = e.id WHERE f.ativo=1"): self.tree_func.insert("", END, values=r)

    def view_desligados(self):
        for widget in self.container.winfo_children(): widget.destroy()
        tb.Label(self.container, text="FUNCIONÁRIOS DESLIGADOS", font=("Helvetica", 16, "bold"), bootstyle="danger").pack(pady=15)
        
        f_lista_container = tb.Frame(self.container, padding=20); f_lista_container.pack(fill=BOTH, expand=True)
        
        f_acoes = tb.Frame(f_lista_container); f_acoes.pack(fill=X, pady=(0, 10))
        tb.Button(f_acoes, text="🔄 REATIVAR FUNCIONÁRIO", bootstyle="success", command=lambda: self.mudar_status_func(self.tree_des, 1)).pack(side=LEFT, padx=5)
        tb.Button(f_acoes, text="🗑️ EXCLUIR PERMANENTE", bootstyle="danger-outline", command=lambda: self.excluir_registro("funcionarios", self.tree_des, self.view_desligados)).pack(side=LEFT, padx=5)

        cols = ("ID", "MAT", "NOME", "CPF", "EMPRESA")
        self.tree_des = tb.Treeview(f_lista_container, columns=cols, show="headings", bootstyle="danger", height=15)
        for c in cols: self.tree_des.heading(c, text=c); self.tree_des.column(c, anchor=CENTER)
        self.tree_des.column("NOME", width=350, anchor=W); self.tree_des.pack(fill=BOTH, expand=True)
        for r in db.db_get("SELECT f.id, f.matricula, f.nome, f.cpf, e.nome FROM funcionarios f JOIN empresas e ON f.empresa_id = e.id WHERE f.ativo=0"): self.tree_des.insert("", END, values=r)

    def desligar_funcionario(self):
        self.mudar_status_func(self.tree_func, 0)

    def mudar_status_func(self, tree, novo_status):
        sel = tree.selection()
        if not sel: return
        msg = "Deseja desligar este funcionário?" if novo_status == 0 else "Deseja reativar este funcionário?"
        if messagebox.askyesno("Confirmação", msg):
            db.db_execute("UPDATE funcionarios SET ativo=? WHERE id=?", (novo_status, tree.item(sel)['values'][0]))
            self.view_funcionarios() if novo_status == 0 else self.view_desligados()

    def vincular_empresa_form(self):
        res = db.db_get("SELECT cnpj, nome_fantasia FROM empresas WHERE nome=?", (self.cb_emp_f.get(),))
        if res: self.var_cnpj_f.set(res[0][0]); self.var_fant_f.set(res[0][1])

    def salvar_funcionario(self):
        try:
            nome, cpf, emp = self.en_nome_f.get().upper(), self.var_cpf.get(), self.cb_emp_f.get()
            if not (nome and cpf and emp): return messagebox.showwarning("Atenção", "Campos obrigatórios!")
            e_id = db.db_get("SELECT id FROM empresas WHERE nome=?", (emp,))[0][0]
            s_id = db.db_get("SELECT id FROM setores WHERE nome=?", (self.cb_set_f.get(),))[0][0]
            f_id = db.db_get("SELECT id FROM funcoes WHERE nome=?", (self.cb_fun_f.get(),))[0][0]
            if self.editing_id:
                db.db_execute("UPDATE funcionarios SET nome=?, cpf=?, empresa_id=?, setor_id=?, funcao_id=?, telefone=?, data_admissao=?, nome_fantasia_func=?, cnpj_func=? WHERE id=?", (nome, cpf, e_id, s_id, f_id, self.var_tel.get(), self.var_adm.get(), self.var_fant_f.get(), self.var_cnpj_f.get(), self.editing_id))
            else:
                mat = f"{db.db_get('SELECT COUNT(id) FROM funcionarios')[0][0] + 1:03d}"
                db.db_execute("INSERT INTO funcionarios (nome, cpf, empresa_id, matricula, setor_id, funcao_id, telefone, data_admissao, nome_fantasia_func, cnpj_func, ativo) VALUES (?,?,?,?,?,?,?,?,?,?,1)", (nome, cpf, e_id, mat, s_id, f_id, self.var_tel.get(), self.var_adm.get(), self.var_fant_f.get(), self.var_cnpj_f.get()))
            self.view_funcionarios()
        except Exception as e: messagebox.showerror("Erro", f"Erro: {e}")

    def carregar_edicao_func(self):
        sel = self.tree_func.selection()
        if not sel: return
        res = db.db_get("SELECT f.nome, f.cpf, f.telefone, e.nome, s.nome, fu.nome, f.data_admissao, IFNULL(f.cnpj_func, ''), IFNULL(f.nome_fantasia_func, '') FROM funcionarios f JOIN empresas e ON f.empresa_id = e.id JOIN setores s ON f.setor_id = s.id JOIN funcoes fu ON f.funcao_id = fu.id WHERE f.id = ?", (self.tree_func.item(sel)['values'][0],))
        if res:
            self.editing_id = self.tree_func.item(sel)['values'][0]
            self.en_nome_f.delete(0, END); self.en_nome_f.insert(0, res[0][0])
            self.var_cpf.set(res[0][1]); self.var_tel.set(res[0][2]); self.cb_emp_f.set(res[0][3]); self.cb_set_f.set(res[0][4]); self.cb_fun_f.set(res[0][5]); self.var_adm.set(res[0][6]); self.var_cnpj_f.set(res[0][7]); self.var_fant_f.set(res[0][8])

    def view_generic(self, titulo, tabela, label, reload_cmd, extra=False):
        for widget in self.container.winfo_children(): widget.destroy()
        tb.Label(self.container, text=titulo, font=("Helvetica", 16, "bold")).pack(pady=15)
        f_form = tb.Labelframe(self.container, text=f" Cadastro de {label} ", padding=15); f_form.pack(fill=X, padx=20)
        tb.Label(f_form, text=f"Nome:").pack(side=LEFT, padx=5)
        en_nome = tb.Entry(f_form, width=30); en_nome.pack(side=LEFT, padx=5)
        en_e1 = None; en_e2 = None
        if extra:
            tb.Label(f_form, text="Fantasia:").pack(side=LEFT, padx=5); en_e1 = tb.Entry(f_form, width=30); en_e1.pack(side=LEFT, padx=5)
            tb.Label(f_form, text="CNPJ:").pack(side=LEFT, padx=5); en_e2 = tb.Entry(f_form, width=20); en_e2.pack(side=LEFT, padx=5); en_e2.bind("<KeyRelease>", self.formatar_cnpj)
        def salvar():
            if not en_nome.get(): return
            if extra: db.db_execute(f"INSERT INTO {tabela} (nome, nome_fantasia, cnpj) VALUES (?,?,?)", (en_nome.get().upper(), en_e1.get().upper(), en_e2.get()))
            else: db.db_execute(f"INSERT INTO {tabela} (nome) VALUES (?)", (en_nome.get().upper(),))
            reload_cmd()
        tb.Button(f_form, text="💾 SALVAR", bootstyle="success", command=salvar).pack(side=LEFT, padx=15)
        
        f_lista_container = tb.Frame(self.container, padding=20); f_lista_container.pack(fill=BOTH, expand=True)
        
        f_acoes = tb.Frame(f_lista_container); f_acoes.pack(fill=X, pady=(0, 10))
        tb.Button(f_acoes, text="🗑 EXCLUIR SELECIONADO", bootstyle="danger", command=lambda: self.excluir_registro(tabela, tree, reload_cmd)).pack(side=LEFT)

        cols = ("ID", "NOME") if not extra else ("ID", "RAZÃO", "FANTASIA", "CNPJ")
        tree = tb.Treeview(f_lista_container, columns=cols, show="headings", bootstyle="info")
        for c in cols: tree.heading(c, text=c); tree.column(c, anchor=CENTER)
        tree.pack(fill=BOTH, expand=True)
        for r in db.db_get(f"SELECT id, nome" + (", nome_fantasia, cnpj" if extra else "") + f" FROM {tabela}"): tree.insert("", END, values=r)

    def view_empresas(self): self.view_generic("GESTÃO DE EMPRESAS", "empresas", "Empresa", self.view_empresas, True)
    def view_setores(self): self.view_generic("GESTÃO DE SETORES", "setores", "Setor", self.view_setores)
    def view_funcoes(self): self.view_generic("GESTÃO DE FUNÇÕES", "funcoes", "Função", self.view_funcoes)

    def excluir_registro(self, tabela, tree, reload_cmd):
        sel = tree.selection()
        if sel and messagebox.askyesno("Confirmar", "Deseja excluir permanentemente?"):
            db.db_execute(f"DELETE FROM {tabela} WHERE id=?", (tree.item(sel)['values'][0],)); reload_cmd()

    def view_folhas_ponto(self):
        for widget in self.container.winfo_children(): widget.destroy()
        tb.Label(self.container, text="GERAÇÃO DE FOLHAS DE PONTO", font=("Helvetica", 16, "bold")).pack(pady=15)
        f_opc = tb.Frame(self.container, padding=20); f_opc.pack(fill=X)
        tb.Button(f_opc, text="👤 IMPRIMIR INDIVIDUAL", bootstyle="info", command=self.popup_folha_individual, width=30).pack(side=LEFT, padx=10)
        tb.Button(f_opc, text="🏢 IMPRIMIR TODA A EMPRESA", bootstyle="success", command=self.popup_folha_empresa, width=30).pack(side=LEFT, padx=10)

    def popup_folha_individual(self):
        pop = Toplevel(self); pop.title("Individual"); pop.geometry("500x600")
        tb.Label(pop, text="BUSCAR FUNCIONÁRIO (ATIVO):").pack(pady=5); en_bus = tb.Entry(pop); en_bus.pack(fill=X, padx=20, pady=5)
        tree = tb.Treeview(pop, columns=("ID", "NOME", "EMPRESA"), show="headings", height=8)
        for c in ("ID", "NOME", "EMPRESA"): tree.heading(c, text=c); tree.column(c, width=150)
        tree.pack(padx=20, pady=5, fill=X)
        def fil(e=None):
            for i in tree.get_children(): tree.delete(i)
            for r in db.db_get("SELECT f.id, f.nome, e.nome FROM funcionarios f JOIN empresas e ON f.empresa_id = e.id WHERE f.nome LIKE ? AND f.ativo=1", (f"%{en_bus.get().upper()}%",)): tree.insert("", END, values=r)
        en_bus.bind("<KeyRelease>", fil); fil()
        f_data = tb.Frame(pop); f_data.pack(pady=10)
        tb.Label(f_data, text="MÊS:").grid(row=0, column=0, padx=5); cb_mes = tb.Combobox(f_data, values=self.meses_lista, state="readonly", width=12); cb_mes.grid(row=0, column=1, padx=5); cb_mes.current(datetime.now().month - 1)
        tb.Label(f_data, text="ANO:").grid(row=0, column=2, padx=5); cb_ano = tb.Combobox(f_data, values=[str(y) for y in range(2024, 2031)], state="readonly", width=8); cb_ano.grid(row=0, column=3, padx=5); cb_ano.set(str(datetime.now().year))
        cb_mod = tb.Combobox(pop, values=["FOLHA DE PONTO NORMAL", "FOLHA DE PONTO SALÃO"], state="readonly"); cb_mod.current(0); cb_mod.pack(pady=10)
        def gerar():
            if tree.selection():
                m, a = self.meses_lista.index(cb_mes.get()) + 1, int(cb_ano.get())
                timestamp = datetime.now().strftime("%H%M%S")
                filename = f"Folha_{tree.item(tree.selection())['values'][1].replace(' ', '_')}_{m:02d}_{a}_{timestamp}.pdf"
                self.processar_pdf([tree.item(tree.selection())['values'][0]], cb_mod.get(), m, a, filename); pop.destroy()
        tb.Button(pop, text="GERAR PDF", bootstyle="success", command=gerar).pack(pady=20)

    def popup_folha_empresa(self):
        pop = Toplevel(self); pop.title("Empresa"); pop.geometry("400x450")
        tb.Label(pop, text="SELECIONE A EMPRESA:").pack(pady=10); cb_e = tb.Combobox(pop, values=[e[1] for e in db.db_get("SELECT id, nome FROM empresas")], state="readonly"); cb_e.pack(pady=5)
        f_data = tb.Frame(pop); f_data.pack(pady=15)
        tb.Label(f_data, text="MÊS:").grid(row=0, column=0, padx=5); cb_mes = tb.Combobox(f_data, values=self.meses_lista, state="readonly", width=12); cb_mes.grid(row=0, column=1, padx=5); cb_mes.current(datetime.now().month - 1)
        tb.Label(f_data, text="ANO:").grid(row=0, column=2, padx=5); cb_ano = tb.Combobox(f_data, values=[str(y) for y in range(2024, 2031)], state="readonly", width=8); cb_ano.grid(row=0, column=3, padx=5); cb_ano.set(str(datetime.now().year))
        cb_mod = tb.Combobox(pop, values=["FOLHA DE PONTO NORMAL", "FOLHA DE PONTO SALÃO"], state="readonly"); cb_mod.current(0); cb_mod.pack(pady=10)
        def gerar():
            if cb_e.get():
                m, a = self.meses_lista.index(cb_mes.get()) + 1, int(cb_ano.get())
                ids = [r[0] for r in db.db_get("SELECT f.id FROM funcionarios f JOIN empresas e ON f.empresa_id = e.id WHERE e.nome=? AND f.ativo=1", (cb_e.get(),))]
                timestamp = datetime.now().strftime("%H%M%S")
                filename = f"Folhas_{cb_e.get().replace(' ', '_')}_{m:02d}_{a}_{timestamp}.pdf"
                self.processar_pdf(ids, cb_mod.get(), m, a, filename); pop.destroy()
        tb.Button(pop, text="GERAR TODOS", bootstyle="success", command=gerar).pack(pady=20)

    def processar_pdf(self, ids, modelo, mes, ano, sugestao_nome):
        path = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile=sugestao_nome)
        if not path: return
        doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=25, rightMargin=25, topMargin=15, bottomMargin=15)
        elements = []
        for fid in ids: self.criar_pagina_ponto(elements, fid, modelo, mes, ano)
        doc.build(elements); os.startfile(path)

    def criar_pagina_ponto(self, elements, func_id, modelo, mes, ano):
        res = db.db_get("""SELECT f.nome, e.nome, s.nome, fu.nome, f.matricula, f.cpf, IFNULL(e.nome_fantasia, e.nome), IFNULL(f.nome_fantasia_func, ''), IFNULL(e.cnpj, '') FROM funcionarios f JOIN empresas e ON f.empresa_id = e.id JOIN setores s ON f.setor_id = s.id JOIN funcoes fu ON f.funcao_id = fu.id WHERE f.id = ?""", (func_id,))
        if not res: return
        info = res[0]
        st = getSampleStyleSheet()
        elements.append(Paragraph(f"<b>{modelo}</b>", st['Title']))
        elements.append(Spacer(1, 5))
        elements.append(Paragraph(f"<font size=8><b>EMPRESA:</b> {info[1]} ({info[6]}) &nbsp;&nbsp; <b>CNPJ:</b> {info[8]}<br/>"
                                 f"<b>FUNCIONÁRIO:</b> {info[0]} &nbsp;&nbsp; <b>MATRÍCULA:</b> {info[4]}<br/>"
                                 f"<b>SETOR:</b> {info[2]} &nbsp;&nbsp; <b>FUNÇÃO:</b> {info[3]} &nbsp;&nbsp; <b>MÊS/ANO:</b> {mes:02d}/{ano}</font>", st['Normal']))
        elements.append(Spacer(1, 10))
        headers = ["DATA", "DIA", "ENTRADA", "INICIO INTERVALO", "FIM INTERVALO", "SAIDA", "ASSINATURA"] if "SALÃO" in modelo else ["DATA", "DIA", "ENTRADA", "JUST.", "ASSINATURA", "SAIDA", "JUST.", "ASSINATURA"]
        col_widths = [45, 30, 60, 95, 95, 60, 155] if "SALÃO" in modelo else [45, 30, 55, 45, 125, 55, 45, 140]
        data = [headers]; num_dias = calendar.monthrange(ano, mes)[1]
        table_style = [('GRID', (0,0), (-1,-1), 0.5, colors.black), ('FONTSIZE', (0,0), (-1,-1), 7.5), ('ALIGN', (0,0), (-1,-1), 'CENTER'), ('VALIGN', (0,0), (-1,-1), 'MIDDLE'), ('BACKGROUND', (0,0), (-1,0), colors.lightgrey)]
        for d in range(1, num_dias + 1):
            dt = datetime(ano, mes, d); dia_sem = ["SEG", "TER", "QUA", "QUI", "SEX", "SÁB", "DOM"][dt.weekday()]
            data.append([f"{d:02d}/{mes:02d}", dia_sem] + [""] * (len(headers) - 2))
            if dt.weekday() >= 5: table_style.append(('BACKGROUND', (0, d), (-1, d), colors.whitesmoke))
        t = Table(data, colWidths=col_widths, rowHeights=18); t.setStyle(TableStyle(table_style)); elements.append(t)
        elements.append(Spacer(1, 20)); elements.append(Table([["___________________________________", "___________________________________"], ["ASSINATURA DO FUNCIONÁRIO", "ASSINATURA DA EMPRESA"]], colWidths=[270, 270], style=[('ALIGN', (0,0), (-1,-1), 'CENTER'), ('FONTSIZE', (0,0), (-1,-1), 8)]))
        elements.append(PageBreak())

    def formatar_cpf(self, event):
        if event.keysym in ('BackSpace', 'Delete'): return
        v = "".join(filter(str.isdigit, self.var_cpf.get()))[:11]; f = ""
        for i, n in enumerate(v):
            if i == 3 or i == 6: f += "."
            if i == 9: f += "-"
            f += n
        self.var_cpf.set(f); self.after(10, lambda: event.widget.icursor(len(f)))

    def formatar_cnpj(self, event):
        if event.keysym in ('BackSpace', 'Delete'): return
        v = "".join(filter(str.isdigit, event.widget.get()))[:14]; f = ""
        for i, n in enumerate(v):
            if i == 2 or i == 5: f += "."
            if i == 8: f += "/"; 
            if i == 12: f += "-"
            f += n
        event.widget.delete(0, END); event.widget.insert(0, f)

    def formatar_data(self, event):
        if event.keysym in ('BackSpace', 'Delete'): return
        v = "".join(filter(str.isdigit, self.var_adm.get()))[:8]; f = ""
        for i, n in enumerate(v):
            if i == 2 or i == 4: f += "/"
            f += n
        self.var_adm.set(f); self.after(10, lambda: event.widget.icursor(len(f)))

    def formatar_telefone(self, event):
        if event.keysym in ('BackSpace', 'Delete'): return
        v = "".join(filter(str.isdigit, self.var_tel.get()))[:11]; f = ""
        for i, n in enumerate(v):
            if i == 0: f += "("
            if i == 2: f += ") "
            if i == 7: f += "-"
            f += n
        self.var_tel.set(f); self.after(10, lambda: event.widget.icursor(len(f)))

if __name__ == "__main__":
    app = RHBestFork()
    app.mainloop()