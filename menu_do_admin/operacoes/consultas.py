import sqlite3
import tkinter as tk
from tkinter import ttk,messagebox
from ttkthemes import ThemedStyle
from PIL import Image, ImageTk
import sqlparse
from sqlparse.sql import IdentifierList, Identifier
from sqlparse.tokens import Keyword

class TabelaDinamica(tk.Frame):

    def __init__(self, parent, db_path, query, opcao):
        super().__init__(parent)
        self.db_path = db_path
        self.base_query = query
        #self.params = params
        self.nome_tabela = self.extrair_nome_tabela(query)
        self.opcao = opcao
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
        if self.opcao==1:
           self.colunas = [descricao[0] for descricao in cursor.description] + ["Atualizar"]
        else:
           self.colunas = [descricao[0] for descricao in cursor.description]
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
        self.combo_linhas = ttk.Combobox(
            frame_filtros,
            values=[5, 10, 25, 50, 100],
            textvariable=self.linhas_por_pagina,
            state="readonly",
            width=5,
        )
        self.combo_linhas.pack(side="left", padx=2)
        self.combo_linhas.bind("<<ComboboxSelected>>", self.mudar_limite_linhas)

        # --- Centro: Treeview (Tabela) ---
        frame_tabela = tk.Frame(self)
        frame_tabela.pack(fill="both", expand=True, padx=10, pady=5)

        self.tree = ttk.Treeview(
            frame_tabela, columns=self.colunas, show="headings"
        )
        self.tree.pack(side="left", fill="both", expand=True)

        # Scrollbar
        scrollbar = ttk.Scrollbar(
            frame_tabela, orient="vertical", command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # Configurar Cabeçalhos e Evento de Clique para Ordenar
        for col in self.colunas:
            if col == "Atualizar":
              self.tree.heading(col, text="Ações")
              self.tree.column(col, width=100, anchor="center")
            else:
              self.tree.heading(col, text=col, command=lambda c=col: self.ordenar_por_coluna(c))
              self.tree.column(col, width=120, anchor="w")

        # --- Barra Inferior: Paginação ---
        self.frame_paginacao = tk.Frame(self)
        self.frame_paginacao.pack(fill="x", padx=10, pady=5)

        self.btn_anterior = tk.Button(
            self.frame_paginacao, text="◀ Recuar", command=self.pagina_anterior
        )
        self.btn_anterior.pack(side="left", padx=5)

        self.lbl_info_pag = tk.Label(self.frame_paginacao, text="Página 1 de 1")
        self.lbl_info_pag.pack(side="left", expand=True)

        self.btn_proximo = tk.Button(
            self.frame_paginacao, text="Avançar ▶", command=self.proxima_pagina
        )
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
        lbl = tk.Label(self.tw, text=texto_celula, justify="left",
                       background="#ffffe0", relief="solid", borderwidth=1,
                       wraplength=300, font=("tahoma", "10", "normal"))
        lbl.pack(ipadx=5, ipady=3)
        
        # Fecha o tooltip automaticamente se o rato sair completamente da tabela
        self.tree.bind("<Leave>", lambda e: self.fechar_tooltip())

    def fechar_tooltip(self):
      if self.tw:
        self.tw.destroy()
        self.tw = None
      self.ultimo_item_col = (None, None)
    """ ---versão clicar 
    def mostrar_tooltip_celula(self, event):
   
     region = self.tree.identify_region(event.x, event.y)
    
    # Garante que o clique foi numa célula de dados
     if region == "cell":
        column = self.tree.identify_column(event.x)
        item_id = self.tree.identify_row(event.y)
        
        # Converte a string da coluna (ex: '#1') em índice numérico (0)
        col_index = int(column.replace("#", "")) - 1
        valores = self.tree.item(item_id, "values")
        
        if valores and col_index < len(valores):
            texto_celula = valores[col_index]
            
            # Criar janela pop-up temporária
            tw = tk.Toplevel(self)
            tw.wm_overrideredirect(True) # Remove as bordas da janela de sistema
            
            # Posiciona a janela perto do cursor do rato
            x = event.x_root + 15
            y = event.y_root + 10
            tw.wm_geometry(f"+{x}+{y}")
            
            # Label com fundo amarelo estilo tooltip tradicional
            lbl = tk.Label(tw, text=texto_celula, justify="left",
                           background="#ffffe0", relief="solid", borderwidth=1,
                           wraplength=300, font=("tahoma", "10", "normal"))
            lbl.pack(ipadx=5, ipady=3)
            
            # Fecha o tooltip automaticamente quando o rato sai da tabela ou clica fora
            tw.bind("<FocusOut>", lambda e: tw.destroy())
            lbl.bind("<Leave>", lambda e: tw.destroy())
            # Força o foco para fechar se clicar noutro sítio
            tw.focus_set()"""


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
            if self.opcao==1:
               valores_com_botao = list(linha) + ["Atualizar"]
            else:
               valores_com_botao = list(linha) 
            self.tree.insert("", "end", values=valores_com_botao)

        # Atualizar componentes informativos e botões
        self.lbl_info_pag.config(
            text=f"Página {self.pagina_atual} de {total_paginas} (Total: {total_linhas} registos)"
        )

        self.btn_anterior.config(
            state="normal" if self.pagina_atual > 1 else "disabled"
        )
        self.btn_proximo.config(
            state="normal" if self.pagina_atual < total_paginas else "disabled"
        )

    # --- Lógica de Ordenação ---
    """def ordenar_por_coluna(self, col):
       """ """Ordena a lista filtrada com base na coluna clicada.""""""
        idx_coluna = self.colunas.index(col)

        # Tenta converter para float/int para ordenação numérica correta, senão usa string
        def chave_ordenacao(linha):
            valor = linha[idx_coluna]
            try:
                return float(valor)
            except (ValueError, TypeError):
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
            )  # Mostra apenas na coluna ativa

        self.atualizar_tabela()
    """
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
                valor_limpo = valor.replace('€', '').replace(' ', '').replace('+', '')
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
        indice_coluna = int(coluna_id.replace("#", "")) - 1
        
        # Verifica se o índice corresponde à coluna "Atualizar" (última coluna)
        if indice_coluna == len(self.colunas) - 1:
            valores_da_linha = self.tree.item(item_id, "values")
            
            if valores_da_linha:
                # Executa a função de atualização passando os dados da linha selecionada
                 self.executar_atualizacao_registo(item_id, self.nome_tabela,valores_da_linha)

    def executar_atualizacao_registo(self, item_id, nome_tabela,valores):

     root = tk.Toplevel()
     root.title("Tabela Dinâmica Genérica - SQLite")
     #root.geometry("500x200")

     logo_original = Image.open("fotos/cinema-movie-camera.webp")
     logo_resize = logo_original.resize((120, 120), Image.Resampling.LANCZOS)
     img_logo = ImageTk.PhotoImage(logo_resize)
     icon_resize = logo_original.resize((32, 32), Image.Resampling.LANCZOS)
     img_icon = ImageTk.PhotoImage(icon_resize)
     root.iconphoto(False, img_icon)
     
     if nome_tabela != 'Filme':
        label_telefone = tk.Label(root, text="Insira o número de telemóvel:", bg="#f0f0f0", font=("Arial", 10))
        label_telefone.grid(row=0, column=0, padx=20, pady=(20, 5), sticky="w")
                
        entry_telefone = ttk.Entry(root, width=30, font=("Arial", 10))
        entry_telefone.grid(row=0, column=1, padx=20, pady=(20, 5), sticky="w")

        label_email = tk.Label(root, text="Insira o email:", bg="#f0f0f0", font=("Arial", 10))
        label_email.grid(row=1, column=0, padx=20, pady=(20, 5), sticky="w")
                
        entry_email = ttk.Entry(root, width=30, font=("Arial", 10))
        entry_email.grid(row=1, column=1, padx=20, pady=(20, 5), sticky="w")

        if nome_tabela=="Cliente":
            tk.Label(root, text="Selecione o estado:", bg="#f0f0f0", font=("Arial", 10)).grid(row=2, column=0, padx=20, pady=10, sticky="w")
            combo_estado = ttk.Combobox(root, values=['Ativo','Inativo'], state="readonly")
            combo_estado.grid(row=2, column=1, padx=20, pady=10, sticky="ew")
     else:
        label_preco = tk.Label(root, text="Insira o preco:", bg="#f0f0f0", font=("Arial", 10))
        label_preco.grid(row=0, column=0, padx=20, pady=(20, 5), sticky="w")
                
        spin_preco = ttk.Spinbox(root, from_=0.00, to=500.00, increment=0.01, width=28, font=("Arial", 10))
        spin_preco.set(0.00) 
        spin_preco.grid(row=0, column=1, padx=20, pady=(20, 5), sticky="w")

     btn_atualizar = ttk.Button(root, text="Atualizar Dados", width=20, command=lambda:update())
     btn_atualizar.grid(row=3, column=0, padx=20, pady=10, sticky="w")
     self.atualizar_tabela()

     def update():
        conn_sub = sqlite3.connect('cinema_database.db')
        curr_sub = conn_sub.cursor()
        id = valores[0]
        if nome_tabela!='Filme':
            novo_telefone = entry_telefone.get()
            novo_email = entry_email.get()
            if nome_tabela=='Cliente':
                estado=combo_estado.get()
        else:
            novo_preco = spin_preco.get()
        if nome_tabela!='Filme':
            if nome_tabela=='Cliente':
               print(nome_tabela)
               consulta = "UPDATE Cliente SET telefone = ?,email=?,estado=? WHERE id_cliente = ?"
               curr_sub.execute(consulta, (novo_telefone, novo_email,estado,id))
            else:
               consulta = "UPDATE Produtora SET telefone = ?,email=? WHERE id_produtora = ?"
               curr_sub.execute(consulta, (novo_telefone, novo_email,id))
        else:
               consulta = "UPDATE Filme SET preco = ? WHERE id_filme = ?"
               curr_sub.execute(consulta, (novo_preco, id))
        conn_sub.commit()
        messagebox.showinfo("Sucesso","Registo atualizado com sucesso!")
        root.destroy()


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

def executar_consulta(tipo_consulta):
    
    root = tk.Toplevel()
    root.title("Tabela Dinâmica Genérica - SQLite")
    root.geometry("1100x550")
    style = ThemedStyle(root)
    style.set_theme("breeze")

    logo_original = Image.open("fotos/cinema-movie-camera.webp")
    logo_resize = logo_original.resize((120, 120), Image.Resampling.LANCZOS)
    img_logo = ImageTk.PhotoImage(logo_resize)
    icon_resize = logo_original.resize((32, 32), Image.Resampling.LANCZOS)
    img_icon = ImageTk.PhotoImage(icon_resize)
    root.iconphoto(False, img_icon)
    
    if tipo_consulta=="Clientes":
        consulta_selecionada="SELECT c.id_cliente,c.nome as nome ,c.email,c.telefone AS telemóvel,p.nome as país, c.data_nascimento, c.estado, COALESCE(MAX(t.data_transmissao), 'Não há') AS 'Data da última visualização' FROM Cliente c JOIN Pais p ON c.id_pais = p.id_pais LEFT JOIN Transmissao t ON t.id_cliente = c.id_cliente GROUP BY c.id_cliente ORDER BY c.nome;"
        opcao=1
    elif tipo_consulta=="Filmes":
        consulta_selecionada="SELECT f.id_filme,f.titulo,f.ano,f.duracao as minutos,g.descricao as Gênero,p.nome as produtora, CONCAT(f.preco,'€') as preco FROM Filme f JOIN Genero g ON f.id_genero = g.id_genero JOIN Produtora p ON p.id_produtora = f.id_produtora"
        opcao=1
    elif tipo_consulta=="Produtoras":
        consulta_selecionada="SELECT p.id_produtora,p.nome,pa.nome as país,p.data_fundacao,p.telefone,p.email FROM Produtora p JOIN Pais pa ON p.id_pais = pa.id_pais"
        opcao=1
    elif tipo_consulta=="Atores": 
        consulta_selecionada="""SELECT  a.nome AS nome_ator, a.data_nascimento AS ano_nascimento, pa.nome AS nome_produtora, p_ator.nome AS pais_ator,
    p_prod.nome AS pais_protutora, GROUP_CONCAT(g.descricao, ',') AS generos, GROUP_CONCAT(f.titulo,',' ) AS filmes
    FROM Ator a JOIN Filme_Ator fa ON a.id_ator = fa.id_ator JOIN Filme f ON fa.id_filme = f.id_filme JOIN Produtora pa ON f.id_produtora = pa.id_produtora
    JOIN Pais p_ator ON a.id_pais = p_ator.id_pais JOIN Pais p_prod ON pa.id_pais = p_prod.id_pais JOIN Genero g ON f.id_genero = g.id_genero
    GROUP BY a.nome,  a.data_nascimento,  pa.nome,  p_ator.nome,  p_prod.nome;"""
        opcao=0
    elif tipo_consulta=="Share Avaliações":
        consulta_selecionada="""SELECT f.titulo, COUNT(fb.id_feedback) AS total_avaliacoes, CONCAT(ROUND(
        (COUNT(CASE WHEN fb.classificacao >= 3 THEN 1 END) * 100.0) / COUNT(fb.id_feedback), 
        2),'%') AS percentagem_avaliacoes_positivas,  
        CONCAT(ROUND( (COUNT(CASE WHEN fb.classificacao <3  THEN 1 END) * 100.0) / COUNT(fb.id_feedback), 
        2 ),'%') AS percentagem_avaliacoes_negativas
        FROM Feedback fb JOIN Filme f ON fb.id_filme = f.id_filme  GROUP BY f.id_filme, f.titulo
        HAVING COUNT(fb.id_feedback) > 0 ORDER BY total_avaliacoes DESC;"""
        opcao=0
    elif tipo_consulta=="Países Faturamento":
        consulta_selecionada="""SELECT p.nome AS Pais,
                      CONCAT(ROUND(SUM(t.preco_compra),2),' €') AS Faturamento_Total,
                      COUNT(DISTINCT t.id_cliente) AS 'Nº de clientes'  FROM Pais p
                      INNER JOIN Cliente c ON p.id_pais = c.id_pais INNER JOIN Transmissao t ON c.id_cliente = t.id_cliente
                      GROUP BY p.nome ORDER BY Faturamento_Total DESC; """
        opcao=0
    elif tipo_consulta=="Clientes por rentabilidade":
        consulta_selecionada="""SELECT c.id_cliente, c.nome, c.email, CONCAT(ROUND(t_agrupado.total_numerico,2),' €') AS total_gasto, 
                            COALESCE(f_agrupado.feedback_medio, 0) AS feedback_medio FROM Cliente c
                           JOIN ( SELECT id_cliente, SUM(preco_compra) AS total_numerico  FROM Transmissao GROUP BY id_cliente
                            ) t_agrupado ON c.id_cliente = t_agrupado.id_cliente LEFT JOIN (
                            SELECT id_cliente, ROUND(AVG(classificacao), 1) AS feedback_medio FROM Feedback
                          GROUP BY id_cliente) f_agrupado ON c.id_cliente = f_agrupado.id_cliente
WHERE t_agrupado.total_numerico > (SELECT AVG(preco_compra) FROM Transmissao) 
ORDER BY t_agrupado.total_numerico DESC; """
        opcao=0
    elif tipo_consulta=="Classificação por produtora":
        consulta_selecionada="""SELECT p.id_produtora,p.nome, pa.nome AS pais, CONCAT(ROUND(SUM(f_agg.faturacao_filme),2),' €') AS faturacao_total, 
        ROUND(AVG(f_agg.reputacao_filme), 1) AS Reputacao FROM Produtora p JOIN Pais pa ON pa.id_pais = p.id_pais
        JOIN Regiao r ON r.id_regiao = pa.id_regiao JOIN (
    -- Subconsulta que calcula as métricas isoladas por filme
     SELECT 
        f.id_filme,
        f.id_produtora,
        (SELECT SUM(t.preco_compra) FROM Transmissao t WHERE t.id_filme = f.id_filme) AS faturacao_filme,
        (SELECT AVG(CAST(fb.classificacao AS FLOAT)) FROM Feedback fb WHERE fb.id_filme = f.id_filme) AS reputacao_filme
    FROM Filme f
) f_agg ON f_agg.id_produtora = p.id_produtora GROUP BY p.id_produtora, p.nome, pa.nome HAVING Reputacao IS NOT NULL ORDER BY Reputacao DESC;
"""    
        opcao=0
    elif tipo_consulta=="Retenção":
        consulta_selecionada="""SELECT c1.mes_atividade AS mes_atual, COUNT(DISTINCT c1.id_cliente) AS clientes_ativos,
    COUNT(DISTINCT c2.id_cliente) AS clientes_retidos, CONCAT(ROUND(COUNT(DISTINCT c2.id_cliente) * 100.0 / COUNT(DISTINCT c1.id_cliente), 2),'%') 
    AS taxa_retencao_percentual
FROM (
    SELECT DISTINCT
        id_cliente,
        date(data_transmissao, 'start of month') AS mes_atividade
    FROM Transmissao
) c1
LEFT JOIN (
    SELECT DISTINCT
        id_cliente,
        date(data_transmissao, 'start of month') AS mes_atividade
    FROM Transmissao
) c2
ON c1.id_cliente = c2.id_cliente
AND c2.mes_atividade = date(c1.mes_atividade, '+1 month')
GROUP BY c1.mes_atividade
ORDER BY c1.mes_atividade;"""
        opcao=0
    elif tipo_consulta=="Análise":
        consulta_selecionada="""SELECT f.mes, CONCAT(f.faturacao_mensal,' €') as 'faturação mensal', ( SELECT CONCAT(ROUND(SUM(f2.faturacao_mensal), 2),' €')
     FROM (
        SELECT strftime('%Y-%m', data_transmissao) AS mes, ROUND(SUM(preco_compra), 2) AS faturacao_mensal
        FROM Transmissao GROUP BY mes
    ) f2
    WHERE f2.mes <= f.mes
) AS faturacao_acumulada,
(
    SELECT CONCAT(ROUND(AVG(ultimo_trimestre.faturacao_mensal), 2),' €')
    FROM (
        SELECT f3.faturacao_mensal
        FROM (
            SELECT strftime('%Y-%m', data_transmissao) AS mes, CONCAT(ROUND(SUM(preco_compra), 2),' €') AS faturacao_mensal
            FROM Transmissao GROUP BY mes
        ) f3
        WHERE f3.mes <= f.mes
        ORDER BY f3.mes DESC
        LIMIT 3
    ) AS ultimo_trimestre
) AS media_movel_3_meses
FROM (
    SELECT strftime('%Y-%m', data_transmissao) AS mes,
    ROUND(SUM(preco_compra), 2) AS faturacao_mensal
    FROM Transmissao
    GROUP BY mes
) f
ORDER BY f.mes;
"""
        opcao=0
    elif tipo_consulta=="RFM":
        consulta_selecionada="""SELECT  c.id_cliente, c.nome, COALESCE(g.total_generos, 0) AS generos_distintos_vistos,
    COALESCE(f.total_feedbacks, 0) AS total_feedbacks_dados, CASE 
        WHEN COALESCE(g.total_generos, 0) >= 4 AND COALESCE(f.total_feedbacks, 0) >= 7 THEN 'Cinefilo Crítico'
        WHEN COALESCE(g.total_generos, 0) >= 3 THEN 'Explorador de Conteúdo'
        WHEN COALESCE(f.total_feedbacks, 0) >= 3 THEN 'Crítico Engajado'
        WHEN COALESCE(g.total_generos, 0) > 0 THEN 'Espectador Casual'
        ELSE 'Inativo / Recém-Chegado'
    END AS segmento_marketing
FROM Cliente c
LEFT JOIN (
    -- Subconsulta para contar a variedade de géneros assistidos por cliente
    SELECT t.id_cliente, COUNT(DISTINCT fl.id_genero) AS total_generos
    FROM Transmissao t
    JOIN Filme fl ON t.id_filme = fl.id_filme
    GROUP BY t.id_cliente
) g ON c.id_cliente = g.id_cliente
LEFT JOIN (
    -- Subconsulta para contar o volume de feedbacks de cada cliente
    SELECT fd.id_cliente, COUNT(fd.id_feedback) AS total_feedbacks
    FROM Feedback fd
    GROUP BY fd.id_cliente
) f ON c.id_cliente = f.id_cliente
ORDER BY generos_distintos_vistos DESC, total_feedbacks_dados DESC;"""
        opcao=0
    else:
        consulta_selecionada="""SELECT  nome_produtora, nome_ator, CONCAT(faturacao_total,' €') as 'faturação total', DENSE_RANK() OVER ( PARTITION BY id_produtora 
        ORDER BY faturacao_total DESC ) AS rank_desempenho FROM ( SELECT  p.id_produtora, p.nome AS nome_produtora,
        a.id_ator, a.nome AS nome_ator, ROUND(SUM(t.preco_compra),2) AS faturacao_total FROM Produtora p
        JOIN Filme f ON p.id_produtora = f.id_produtora JOIN Transmissao t ON f.id_filme = t.id_filme
        JOIN Filme_ator fa ON f.id_filme = fa.id_filme JOIN Ator a ON fa.id_ator = a.id_ator GROUP BY p.id_produtora, p.nome, a.id_ator, a.nome
        ) AS dados_faturacao;"""
        opcao=0
    tabela = TabelaDinamica(root, db_path='cinema_database.db', query=consulta_selecionada, opcao=opcao)
    tabela.pack(fill="both", expand=True)

    root.mainloop()



