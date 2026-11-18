import sqlite3
import tkinter as tk
from tkinter import ttk,messagebox,filedialog
from ttkthemes import ThemedStyle
import sqlparse
from sqlparse.sql import IdentifierList, Identifier
from sqlparse.tokens import Keyword
from menu_do_cliente.fatura import descarregar_fatura
from menu_do_cliente.multimedia.video import abrir_visualizacao_video
import cv2
from moviepy import VideoFileClip

class TabelaDinamica(tk.Frame):

    def __init__(self, parent, db_path, query):
        super().__init__(parent)
        self.db_path = db_path
        self.base_query = query
        #self.params = params
        self.nome_tabela = self.extrair_nome_tabela(query)
        # Variáveis de Controle
        self.dados_originais = []
        self.dados_filtrados = []
        self.colunas = []

        self.pagina_atual = 1
        self.linhas_por_pagina = tk.IntVar(value=10)
        self.ordem_reversa = {}  # Controla a direção do clique da coluna

        # Carregar dados iniciais do SQLite
        self.carregar_dados_sqlite()

        # Construir a Interface
        self.criar_widgets()
        self.atualizar_tabela()

    def carregar_dados_sqlite(self):
        """Conecta ao banco e busca os dados e metadados das colunas."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(self.base_query)
        # Captura automaticamente o nome das colunas da consulta
        self.colunas = [descricao[0] for descricao in cursor.description] + ["Fatura"] + ["Vídeo"]

        self.dados_originais = cursor.fetchall()
        self.dados_filtrados = list(self.dados_originais)

        conn.close()

        # Inicializa o controle de ordenação para cada coluna
        self.ordem_reversa = {col: False for col in self.colunas}

    def criar_widgets(self):
        # --- Barra Superior: Filtros e Pesquisa ---
        frame_filtros = tk.Frame(self)
        frame_filtros.pack(fill="x", padx=10, pady=5)

        tk.Label(frame_filtros, text="Filtrar por:").pack(side="left", padx=2)
        self.combo_coluna = ttk.Combobox(
            frame_filtros, values=self.colunas, state="readonly", width=15
        )
        self.combo_coluna.pack(side="left", padx=2)
        if self.colunas:
            self.combo_coluna.current(0)

        tk.Label(frame_filtros, text="Termo:").pack(side="left", padx=2)
        self.var_pesquisa = tk.StringVar()
        self.var_pesquisa.trace_add("write", self.aplicar_filtros)
        self.entry_pesquisa = tk.Entry(
            frame_filtros, textvariable=self.var_pesquisa
        )
        self.entry_pesquisa.pack(side="left", fill="x", expand=True, padx=2)

        tk.Label(frame_filtros, text="Mostrar:").pack(side="left", padx=2)
        self.combo_linhas = ttk.Combobox( frame_filtros, values=[5, 10, 25, 50, 100], textvariable=self.linhas_por_pagina,state="readonly", width=5, )
        self.combo_linhas.pack(side="left", padx=2)
        self.combo_linhas.bind("<<ComboboxSelected>>", self.mudar_limite_linhas)

        # --- Centro: Treeview (Tabela) ---
        frame_tabela = tk.Frame(self)
        frame_tabela.pack(fill="both", expand=True, padx=10, pady=5)

        self.tree = ttk.Treeview( frame_tabela, columns=self.colunas, show="headings")
        self.tree.pack(side="left", fill="both", expand=True)

        # Scrollbar
        scrollbar = ttk.Scrollbar( frame_tabela, orient="vertical", command=self.tree.yview )
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # Configurar Cabeçalhos e Evento de Clique para Ordenar
        for col in self.colunas:
            if col == "Pagar":
              self.tree.heading(col, text="Ações")
              self.tree.column(col, width=100, anchor="center")
            else:
              self.tree.heading(col, text=col, command=lambda c=col: self.ordenar_por_coluna(c))
              self.tree.column(col, width=120, anchor="w")

        # --- Barra Inferior: Paginação ---
        self.frame_paginacao = tk.Frame(self)
        self.frame_paginacao.pack(fill="x", padx=10, pady=5)

        self.btn_anterior = tk.Button( self.frame_paginacao, text="◀ Recuar", command=self.pagina_anterior )
        self.btn_anterior.pack(side="left", padx=5)

        self.lbl_info_pag = tk.Label(self.frame_paginacao, text="Página 1 de 1")
        self.lbl_info_pag.pack(side="left", expand=True)

        self.btn_proximo = tk.Button(  self.frame_paginacao, text="Avançar ▶", command=self.proxima_pagina )
        self.btn_proximo.pack(side="right", padx=5)
        self.tree.bind("<ButtonRelease-1>", self.verificar_clique_botao)

        # Na função criar_widgets, adicione:
        #self.tree.bind("<Double-1>", self.mostrar_tooltip_celula)
        self.tree.bind("<Motion>", self.mostrar_tooltip_celula)
        self.tw = None
        self.ultimo_item_col = (None, None)

    def mostrar_tooltip_celula(self, event):
     region = self.tree.identify_region(event.x, event.y)
    
    # Se não estiver em cima de uma célula de dados, fecha o tooltip existente e sai
     if region != "cell":
        if self.tw:
            self.tw.destroy()
            self.tw = None
            self.ultimo_item_col = (None, None)
        return

     column = self.tree.identify_column(event.x)
     item_id = self.tree.identify_row(event.y)
     col_index = int(column.replace("#", "")) - 1
    
    # Se o rato ainda estiver na mesma célula, não faz nada (evita recriar e piscar)
     if self.ultimo_item_col == (item_id, col_index):
        return
    
    # Se mudou de célula, fecha o tooltip anterior antes de criar o novo
     if self.tw:
        self.tw.destroy()
        self.tw = None

    # Atualiza a célula atual
     self.ultimo_item_col = (item_id, col_index)

     valores = self.tree.item(item_id, "values")
    
     if valores and col_index < len(valores):
        texto_celula = valores[col_index]
        
        # Se a célula estiver vazia, não cria tooltip
        if not str(texto_celula).strip():
            return

        # Criar janela pop-up temporária
        self.tw = tk.Toplevel(self)
        self.tw.wm_overrideredirect(True)
        
        # Posiciona a janela perto do cursor do rato
        x = event.x_root + 15
        y = event.y_root + 10
        self.tw.wm_geometry(f"+{x}+{y}")
        
        # Label com o estilo do tooltip
        lbl = tk.Label(self.tw, text=texto_celula, justify="left", background="#ffffe0", relief="solid", borderwidth=1, wraplength=300,font=("tahoma", "10", "normal"))
        lbl.pack(ipadx=5, ipady=3)
        # Fecha o tooltip automaticamente se o rato sair completamente da tabela
        self.tree.bind("<Leave>", lambda e: self.fechar_tooltip())

    def fechar_tooltip(self):
      if self.tw:
        self.tw.destroy()
        self.tw = None
      self.ultimo_item_col = (None, None)
 
    # --- Lógica de Filtro e Atualização ---
    def aplicar_filtros(self, *args):
        """Filtra dinamicamente os dados originais com base no input do utilizador."""
        termo = self.var_pesquisa.get().lower()
        coluna_selecionada = self.combo_coluna.get()

        if not termo:
            self.dados_filtrados = list(self.dados_originais)
        else:
           idx_coluna = self.colunas.index(coluna_selecionada)
           self.dados_filtrados = [
            linha
        for linha in self.dados_originais
        if str(linha[idx_coluna]).lower().startswith(termo)
    ]
        self.pagina_atual = 1  # Reseta para a primeira página após filtrar
        self.atualizar_tabela()

    def atualizar_tabela(self):
        """Renderiza apenas as linhas correspondentes à página ativa."""
        # Limpar tabela
        for item in self.tree.get_children():
            self.tree.delete(item)

        total_linhas = len(self.dados_filtrados)
        limite = self.linhas_por_pagina.get()

        # Calcular número total de páginas
        total_paginas = max(1, (total_linhas + limite - 1) // limite)

        # Ajustar página atual se estiver fora dos limites
        if self.pagina_atual > total_paginas:
            self.pagina_atual = total_paginas

        # Calcular fatias (slices) da paginação
        inicio = (self.pagina_atual - 1) * limite
        fim = inicio + limite
        dados_pagina = self.dados_filtrados[inicio:fim]

        # Inserir dados visíveis
        for linha in dados_pagina:
            valores_com_botao = list(linha) + ["Emitir fatura"] + ["Ver vídeo"]
            self.tree.insert("", "end", values=valores_com_botao)

        # Atualizar componentes informativos e botões
        self.lbl_info_pag.config( text=f"Página {self.pagina_atual} de {total_paginas} (Total: {total_linhas} registos)")

        self.btn_anterior.config( state="normal" if self.pagina_atual > 1 else "disabled")
        self.btn_proximo.config( state="normal" if self.pagina_atual < total_paginas else "disabled")

    def ordenar_por_coluna(self, col):
     """Ordena a lista filtrada com base na coluna clicada."""
     idx_coluna = self.colunas.index(col)
    
    # Tenta converter para float/int para ordenação numérica correta, senão usa string
     def chave_ordenacao(linha):
        valor = linha[idx_coluna]
        try:
            return float(valor)
        except (ValueError, TypeError):
            # Se for texto, limpa símbolos de moeda, espaços e ajusta a vírgula decimal
            if isinstance(valor, str):
                valor_limpo = valor.replace('€', '').replace(' ', '')
                valor_limpo = valor_limpo.replace(',', '.')  # Transforma "12,50" em "12.50"
                try:
                    return float(valor_limpo)
                except ValueError:
                    pass  # Se falhar, avança para ordenar como string normal
            return str(valor).lower()

    # Inverte a ordem do clique anterior
     reverso = self.ordem_reversa[col]
     self.dados_filtrados.sort(key=chave_ordenacao, reverse=reverso)
     self.ordem_reversa[col] = not reverso
    
    # Atualiza a seta visual no cabeçalho
     for c in self.colunas:
        seta = " 🔽" if self.ordem_reversa[c] else " 🔼"
        self.tree.heading(
            c, text=c + (seta if c == col else "")
        ) # Mostra apenas na coluna ativa
        
     self.atualizar_tabela()

    # --- Lógica de Paginação ---
    def mudar_limite_linhas(self, event):
        self.pagina_atual = 1
        self.atualizar_tabela()

    def pagina_anterior(self):
        if self.pagina_atual > 1:
            self.pagina_atual -= 1
            self.atualizar_tabela()

    def proxima_pagina(self):
        limite = self.linhas_por_pagina.get()
        total_paginas = (len(self.dados_filtrados) + limite - 1) // limite
        if self.pagina_atual < total_paginas:
            self.pagina_atual += 1
            self.atualizar_tabela()

    def verificar_clique_botao(self, event):

     regiao = self.tree.identify_region(event.x, event.y)
    
    # Garante que o clique foi numa célula de dados
     if regiao == "cell":
        coluna_id = self.tree.identify_column(event.x)  # Retorna algo como '#1', '#2', etc.
        item_id = self.tree.identify_row(event.y)
        
        # Converte o ID da coluna para o índice numérico (ex: '#5' vira índice 4)
        print(coluna_id)
        indice_coluna = int(coluna_id.replace("#", "")) - 1
        
        # Verifica se o índice corresponde à coluna "Atualizar" (última coluna)
        valores_da_linha = self.tree.item(item_id, "values")
        if indice_coluna == len(self.colunas) - 2:
            
            if valores_da_linha:
                # Executa a função de atualização passando os dados da linha selecionada
                 descarregar_fatura(item_id, self.nome_tabela,valores_da_linha)


        if indice_coluna == len(self.colunas) -1:
              id_filme = valores_da_linha[1]
             
      #  if indice_coluna == len(self.colunas) - 1:
              conn = sqlite3.connect("cinema_database.db")
              cursor = conn.cursor()
              cursor.execute("SELECT video FROM Filme WHERE id_filme=?",(id_filme,))
              resultado = cursor.fetchone()
              conn.close()
              c = resultado[0]
              abrir_visualizacao_video(c,valores_da_linha[0])

  
    def extrair_nome_tabela(self,query):
      parsed = sqlparse.parse(query)[0]
      from_visto = False
    
      for item in parsed.tokens:
        # Procura a palavra-chave FROM
        if item.is_keyword and item.value.upper() == 'FROM':
            from_visto = True
            continue
        # Após o FROM, captura o identificador da tabela
        if from_visto:
            if isinstance(item, Identifier):
                return item.get_real_name()
      return None