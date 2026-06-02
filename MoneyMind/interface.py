import tkinter as tk
from tkinter import ttk, messagebox

from estilos import (
    COR_FUNDO, COR_PAINEL, COR_CARD, COR_RECEITA, COR_DESPESA,
    COR_ACENTO, COR_TEXTO, COR_SUBTEXTO, COR_BORDA,
    FONTE_TITULO, FONTE_SUBTITULO, FONTE_NORMAL, FONTE_PEQUENA, FONTE_MONO,
    CATEGORIAS, CATEGORIAS_FILTRO,
)
from logica import (
    criar_movimentacao, calcular_saldo,
    calcular_total_receitas, calcular_total_despesas,
    filtrar_por_categoria, remover_movimentacao
)
from dados import carregar_dados, salvar_dados


class MoneyMind(tk.Tk):
    
    def __init__(self):
        super().__init__()

        self.title("MoneyMind — Controle Financeiro")
        self.state("zoomed")       
        self.resizable(True, True) 
        self.configure(bg=COR_FUNDO)

        self.movimentacoes = carregar_dados()

        self._build_ui()

        self._atualizar_tudo()


    def _build_ui(self):
        
        self._build_header()
        corpo = tk.Frame(self, bg=COR_FUNDO)
        corpo.pack(fill="both", expand=True, padx=16, pady=12)

        esq = tk.Frame(corpo, bg=COR_FUNDO, width=300)
        esq.pack(side="left", fill="y")
        esq.pack_propagate(False)  
        self._build_cards(esq)
        self._build_formulario(esq)

        dir_ = tk.Frame(corpo, bg=COR_FUNDO)
        dir_.pack(side="left", fill="both", expand=True, padx=(12, 0))
        self._build_filtro(dir_)
        self._build_tabela(dir_)
        self._build_botoes_acao(dir_)

    def _build_header(self):
        
        header = tk.Frame(self, bg=COR_PAINEL, height=64)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header, text=" MoneyMind",
            font=FONTE_TITULO, bg=COR_PAINEL, fg=COR_ACENTO,
        ).pack(side="left", padx=20, pady=10)

        tk.Label(
            header, text="Controle Financeiro Pessoal",
            font=FONTE_NORMAL, bg=COR_PAINEL, fg=COR_SUBTEXTO,
        ).pack(side="left", pady=10)

    def _build_cards(self, parent):

        frame = tk.Frame(parent, bg=COR_FUNDO)
        frame.pack(fill="x", pady=(0, 10))

        self.lbl_saldo    = self._criar_card(frame, "Saldo Atual", "R$ 0,00", COR_ACENTO)
        self.lbl_receitas = self._criar_card(frame, "Receitas",    "R$ 0,00", COR_RECEITA)
        self.lbl_despesas = self._criar_card(frame, "Despesas",    "R$ 0,00", COR_DESPESA)

    def _criar_card(self, parent, titulo: str, valor_inicial: str, cor: str) -> tk.Label:
   
        card = tk.Frame(parent, bg=COR_CARD)
        card.pack(fill="x", pady=4)

        tk.Label(
            card, text=titulo,
            font=FONTE_PEQUENA, bg=COR_CARD, fg=COR_SUBTEXTO,
        ).pack(anchor="w", padx=12, pady=(8, 0))

        lbl_valor = tk.Label(
            card, text=valor_inicial,
            font=("Segoe UI", 15, "bold"), bg=COR_CARD, fg=cor,
        )
        lbl_valor.pack(anchor="w", padx=12, pady=(0, 8))

        return lbl_valor 

    def _build_formulario(self, parent):

        frame = tk.LabelFrame(
            parent, text="  Nova Movimentação  ",
            bg=COR_PAINEL, fg=COR_ACENTO, font=FONTE_SUBTITULO,
            bd=1, relief="flat", labelanchor="n",
        )
        frame.pack(fill="x", pady=4)

        for rotulo, attr in [("Descrição", "entry_desc"), ("Valor (R$)", "entry_valor")]:
            tk.Label(
                frame, text=rotulo,
                font=FONTE_PEQUENA, bg=COR_PAINEL, fg=COR_SUBTEXTO,
            ).pack(anchor="w", padx=12, pady=(6, 0))

            entry = tk.Entry(
                frame, font=FONTE_NORMAL,
                bg=COR_CARD, fg=COR_TEXTO,
                insertbackground=COR_TEXTO,  
                relief="flat", bd=6,
            )
            entry.pack(fill="x", padx=12, pady=(0, 2))
            setattr(self, attr, entry)  

        tk.Label(
            frame, text="Tipo",
            font=FONTE_PEQUENA, bg=COR_PAINEL, fg=COR_SUBTEXTO,
        ).pack(anchor="w", padx=12, pady=(6, 0))

        self.tipo_var = tk.StringVar(value="Receita")  

        tipo_frame = tk.Frame(frame, bg=COR_PAINEL)
        tipo_frame.pack(fill="x", padx=12)

        for opcao in ("Receita", "Despesa"):
            tk.Radiobutton(
                tipo_frame, text=opcao,
                variable=self.tipo_var, value=opcao,
                bg=COR_PAINEL, fg=COR_TEXTO,
                selectcolor=COR_CARD,
                activebackground=COR_PAINEL,
                font=FONTE_NORMAL,
            ).pack(side="left")

        tk.Label(
            frame, text="Categoria",
            font=FONTE_PEQUENA, bg=COR_PAINEL, fg=COR_SUBTEXTO,
        ).pack(anchor="w", padx=12, pady=(6, 0))

        self.cat_var = tk.StringVar(value="Alimentação") 

        ttk.Combobox(
            frame, textvariable=self.cat_var,
            values=CATEGORIAS,
            state="readonly",      
            font=FONTE_NORMAL,
        ).pack(fill="x", padx=12, pady=(0, 10))

        tk.Button(
            frame, text="＋  Adicionar",
            font=FONTE_SUBTITULO,
            bg=COR_ACENTO, fg="white",
            activebackground="#4f46e5",
            bd=0, padx=10, pady=8,
            cursor="hand2",
            command=self._acao_adicionar,
        ).pack(fill="x", padx=12, pady=(0, 12))

    def _build_filtro(self, parent):

        frame = tk.Frame(parent, bg=COR_FUNDO)
        frame.pack(fill="x", pady=(0, 8))

        tk.Label(
            frame, text="Filtrar por categoria:",
            font=FONTE_NORMAL, bg=COR_FUNDO, fg=COR_SUBTEXTO,
        ).pack(side="left")

        self.filtro_var = tk.StringVar(value="Todas")

        combo = ttk.Combobox(
            frame, textvariable=self.filtro_var,
            values=CATEGORIAS_FILTRO,
            state="readonly",
            font=FONTE_NORMAL, width=16,
        )
        combo.pack(side="left", padx=8)

        combo.bind("<<ComboboxSelected>>", lambda e: self._atualizar_tabela())

    def _build_tabela(self, parent):
 
        style = ttk.Style()
        style.theme_use("clam")  

        style.configure(
            "Custom.Treeview",
            background=COR_CARD,
            foreground=COR_TEXTO,
            rowheight=28,
            fieldbackground=COR_CARD,
            bordercolor=COR_BORDA,
            font=FONTE_NORMAL,
        )
        style.configure(
            "Custom.Treeview.Heading",
            background=COR_PAINEL,
            foreground=COR_ACENTO,
            font=FONTE_SUBTITULO,
            relief="flat",
        )
        style.map(
            "Custom.Treeview",
            background=[("selected", COR_ACENTO)],
            foreground=[("selected", "white")],
        )

        colunas = ("Data", "Descrição", "Categoria", "Tipo", "Valor")
        self.tabela = ttk.Treeview(
            parent, columns=colunas,
            show="headings",         
            style="Custom.Treeview",
            height=14,
        )

        larguras = {"Data": 95, "Descrição": 190, "Categoria": 110, "Tipo": 80, "Valor": 100}
        for col in colunas:
            self.tabela.heading(col, text=col)
            self.tabela.column(col, width=larguras[col], anchor="center")

        scroll = ttk.Scrollbar(parent, orient="vertical", command=self.tabela.yview)
        self.tabela.configure(yscroll=scroll.set)

        self.tabela.pack(side="left", fill="both", expand=True)
        scroll.pack(side="left", fill="y")

    def _build_botoes_acao(self, parent):
        
        frame = tk.Frame(parent, bg=COR_FUNDO)
        frame.pack(fill="x", pady=(8, 0))

        tk.Button(
            frame, text="🗑  Remover selecionado",
            font=FONTE_NORMAL,
            bg=COR_DESPESA, fg="white",
            activebackground="#dc2626",
            bd=0, padx=10, pady=6,
            cursor="hand2",
            command=self._acao_remover,
        ).pack(side="left")

        

    def _acao_adicionar(self):
 
        descricao = self.entry_desc.get().strip()

        valor_str = self.entry_valor.get().strip().replace(",", ".")

        if not descricao:
            messagebox.showwarning("Atenção", "Informe uma descrição.")
            return

        try:
            valor = float(valor_str)
            if valor <= 0:
                raise ValueError("Valor deve ser positivo")
        except ValueError:
            messagebox.showwarning("Atenção", "Informe um valor numérico positivo.")
            return

        mov = criar_movimentacao(
            descricao, valor,
            self.tipo_var.get(),
            self.cat_var.get(),
        )
        self.movimentacoes.append(mov)
        salvar_dados(self.movimentacoes)

        self.entry_desc.delete(0, "end")
        self.entry_valor.delete(0, "end")

        self._atualizar_tudo()

    def _acao_remover(self):

        selecionado = self.tabela.selection()

        if not selecionado:
            messagebox.showwarning("Atenção", "Selecione um registro para remover.")
            return

        data, desc, cat, tipo, valor_str = self.tabela.item(selecionado[0], "values")

        valor = float(
            valor_str
            .replace("R$ ", "")
            .replace(".", "")
            .replace(",", ".")
        )

        removido = remover_movimentacao(
            self.movimentacoes,
            data,
            desc,
            cat,
            tipo,
            valor
        )

        print("Removido?", removido)

        salvar_dados(self.movimentacoes)
        self._atualizar_tudo()



    def _atualizar_tudo(self):
  
        self._atualizar_cards()
        self._atualizar_tabela()

    def _atualizar_cards(self):

        saldo = calcular_saldo(self.movimentacoes)
        rec   = calcular_total_receitas(self.movimentacoes)
        des   = calcular_total_despesas(self.movimentacoes)

        cor_saldo = COR_RECEITA if saldo >= 0 else COR_DESPESA

        self.lbl_saldo.config(text=f"R$ {saldo:,.2f}", fg=cor_saldo)
        self.lbl_receitas.config(text=f"R$ {rec:,.2f}")
        self.lbl_despesas.config(text=f"R$ {des:,.2f}")

    def _atualizar_tabela(self):
       
        for row in self.tabela.get_children():
            self.tabela.delete(row)

        filtro_ativo = self.filtro_var.get()

        if filtro_ativo == "Todas":
            lista = self.movimentacoes
        else:
            lista = filtrar_por_categoria(self.movimentacoes, filtro_ativo)
        for mov in reversed(lista):
            self.tabela.insert(
                "", "end",
                values=(
                    mov["data"],
                    mov["descricao"],
                    mov["categoria"],
                    mov["tipo"],
                    f"R$ {mov['valor']:,.2f}",
                ),
                tags=(mov["tipo"],), 
            )
        self.tabela.tag_configure("Receita", foreground=COR_RECEITA)
        self.tabela.tag_configure("Despesa", foreground=COR_DESPESA)