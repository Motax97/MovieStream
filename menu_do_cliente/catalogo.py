import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import sqlite3
import io
from PIL import Image, ImageTk
from menu_do_cliente.estrelas import StarRating
from datetime import date
from menu_do_cliente.pagamentos import TabelaDinamica
import datetime

def abrir_checkout(nome_filme, genero, ano, classificacao, preco,id_cliente,id_filme):

    janela_checkout = tk.Toplevel()
    janela_checkout.title("Checkout de Pagamento")
    janela_checkout.geometry("400x350")
    janela_checkout.resizable(False, False)
    
    # --- Resumo do Filme ---
    tk.Label(janela_checkout, text="Resumo do Pedido", font=("Arial", 14, "bold")).pack(pady=10)
    
    detalhes_filme = f"Filme: {nome_filme}\nGênero: {genero}\nAno: {ano}\nClassificação: {classificacao} ★"
    tk.Label(janela_checkout, text=detalhes_filme, justify="left", font=("Arial", 10)).pack(pady=5)
    tk.Label(janela_checkout, text=f"Total a Pagar: {preco:.2f}€", font=("Arial", 12, "bold"), fg="green").pack(pady=10)
    
    # --- Dados de Pagamento (Simulação) ---
    tk.Label(janela_checkout, text="Nome no Cartão:").pack(anchor="w", padx=40)
    entry_nome = tk.Entry(janela_checkout, width=35)
    entry_nome.pack(pady=2)
    
    tk.Label(janela_checkout, text="Número do Cartão:").pack(anchor="w", padx=40)
    entry_cartao = tk.Entry(janela_checkout, width=35)
    entry_cartao.pack(pady=2)
    
    # --- Função para processar o pagamento ---
    def confirmar_pagamento():
        nome = entry_nome.get().strip()
        cartao = entry_cartao.get().strip()
        
        if not nome or not cartao:
            messagebox.showerror("Erro", "Por favor, preencha todos os campos de pagamento.", parent=janela_checkout)
            return
        conn = sqlite3.connect('cinema_database.db')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO Pagamentos(id_cliente,id_filme,data_pagamento,preco) VALUES(?,?,?,?)",(id_cliente,id_filme,datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S"),preco))
        conn.commit()
        conn.close()
        janela_checkout.nametowidget(".").event_generate("<<PagamentoConfirmado>>")
        # Simulação de sucesso
       # messagebox.showinfo("Sucesso", f"Pagamento de {preco:.2f}€ confirmado! Bom filme!", parent=janela_checkout)
        janela_checkout.destroy()

    # --- Botão de Confirmação ---
    tk.Button( janela_checkout, text="Confirmar Pagamento",  command=confirmar_pagamento,  bg="#4CAF50", fg="white",font=("Arial", 11, "bold"), padx=10,pady=5).pack(pady=20)

def buscar_filmes_da_db(pesquisa="", genero="Todos", ano="Todos", pagina=1, itens_por_pagina=4):

    conn = sqlite3.connect('cinema_database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT f.id_filme,f.titulo,g.descricao,CAST(f.ano AS TEXT),f.capa, COALESCE(ROUND(AVG(fee.classificacao),1),0),f.preco FROM Filme f JOIN Genero g ON g.id_genero = f.id_genero LEFT JOIN Feedback fee ON fee.id_filme = f.id_filme GROUP BY f.id_filme")
    dados = cursor.fetchall()
    conn.close()
    colunas = ["id","titulo", "genero", "ano", "capa","avaliacao","preco"]
    todos_filmes = [dict(zip(colunas, filme)) for filme in dados]
    
    """
    for filme in dados:
    # Criar o dicionário base mapeando as colunas
     filme_dict = dict(zip(colunas, filme))
    
     blob_capa = filme_dict.get("capa")
    
     if blob_capa:
      try:
        # Se a capa vier como string (caminho de arquivo ou base64), trate de acordo:
        if isinstance(blob_capa, str):
            # Se for um caminho de arquivo local:
            img = Image.open(blob_capa)
        elif isinstance(blob_capa, bytes):
            image_data = io.BytesIO(blob_capa)
            img = Image.open(image_data)
        else:
            continue # ou outro tratamento

        img = img.resize((120, 160), Image.Resampling.LANCZOS)
        filme_dict["capa_tk"] = ImageTk.PhotoImage(img)  # Guardar a referência aqui

        
      except Exception as e:
        print(f"Erro ao processar imagem: {e}")

    """
    # Aplicar Filtros (Simulando o WHERE do SQL)
    filmes_filtrados = []
    for filme_dict in todos_filmes:
    # [Mantém a sua lógica de filtros aqui]
     match_pesquisa = pesquisa.lower() in filme_dict["titulo"].lower()
     match_genero = genero == "Todos" or filme_dict["genero"] == genero
     match_ano = ano == "Todos" or str(filme_dict["ano"]) == ano
    
     if match_pesquisa and match_genero and match_ano:
        filmes_filtrados.append(filme_dict)
            
    # Paginação (Simulando LIMIT e OFFSET do SQL)
    total_itens = len(filmes_filtrados)
    total_paginas = max(1, (total_itens + itens_por_pagina - 1) // itens_por_pagina)
    
    offset = (pagina - 1) * itens_por_pagina
    limit = offset + itens_por_pagina
    filmes_da_pagina = map_filmes_db = filmes_filtrados[offset:limit]
    
    return filmes_da_pagina, total_paginas

class CatalogoFilmesApp:
    def __init__(self, root,id_cliente):
        self.root = root
        #self.root.title("Catálogo de Filmes")
        #self.root.geometry("1200x750")
        self.id_cliente = id_cliente
        self.pagina_atual = 1
        self.itens_por_pagina = 4
        self.total_paginas = 1
        
        self.imagem_em_branco = self.criar_imagem_em_branco()
        
        self.criar_zona_filtros()
        self.criar_zona_catalogo()
        self.criar_zona_paginacao()
        self.atualizar_catalogo()

    def criar_imagem_em_branco(self):
        """Gera uma imagem cinzenta padrão caso o filme não tenha capa."""
        img = Image.new('RGB', (120, 180), color='#D3D3D3')
        return ImageTk.PhotoImage(img)

    def criar_zona_filtros(self):
        conn = sqlite3.connect('cinema_database.db')
        cursor = conn.cursor()
        """Cria a barra superior com os campos de pesquisa e filtros."""
        frame_filtros = ttk.LabelFrame(self.root, text=" Filtros de Pesquisa ", padding=10)
        frame_filtros.pack(fill="x", padx=20, pady=10)
        
        # Input de Texto
        ttk.Label(frame_filtros, text="Pesquisar:").grid(row=0, column=0, padx=5)
        self.var_pesquisa = tk.StringVar()
        self.var_pesquisa.trace_add("write", lambda *args: self.resetar_e_atualizar())
        ttk.Entry(frame_filtros, textvariable=self.var_pesquisa, width=25).grid(row=0, column=1, padx=5)
        
        cursor.execute("SELECT descricao FROM Genero ORDER BY descricao")
        generos = [row[0] for row in cursor.fetchall()]
        ttk.Label(frame_filtros, text="Género:").grid(row=0, column=2, padx=5)
        self.combo_genero = ttk.Combobox(frame_filtros, values=["Todos"]+generos, state="readonly", width=15)
        self.combo_genero.set("Todos")
        self.combo_genero.bind("<<ComboboxSelected>>", lambda e: self.resetar_e_atualizar())
        self.combo_genero.grid(row=0, column=3, padx=5)
        
        cursor.execute("SELECT DISTINCT ano FROM Filme ORDER BY ano")
        anos = [row[0] for row in cursor.fetchall()]
        ttk.Label(frame_filtros, text="Ano:").grid(row=0, column=4, padx=5)
        self.combo_ano = ttk.Combobox(frame_filtros, values=["Todos"]+anos, state="readonly", width=10)
        self.combo_ano.set("Todos")
        self.combo_ano.bind("<<ComboboxSelected>>", lambda e: self.resetar_e_atualizar())
        self.combo_ano.grid(row=0, column=5, padx=5)
        conn.close()
        
    def criar_zona_catalogo(self):
        """Cria a área central onde os cartões dos filmes serão renderizados."""
        self.frame_catalogo = ttk.Frame(self.root)
        self.frame_catalogo.pack(fill="both", expand=True, padx=20, pady=10)
        
    def criar_zona_paginacao(self):
        """Cria os controlos de paginação inferiores."""
        frame_paginacao = ttk.Frame(self.root, padding=10)
        frame_paginacao.pack(fill="x", side="bottom")
        
        self.btn_anterior = ttk.Button(frame_paginacao, text="◀ Anterior", command=self.pagina_anterior)
        self.btn_anterior.pack(side="left", padx=10)
        
        self.lbl_pagina = ttk.Label(frame_paginacao, text="Página 1 de 1", font=("Arial", 10, "bold"))
        self.lbl_pagina.pack(side="left", expand=True)
        
        self.btn_seguinte = ttk.Button(frame_paginacao, text="Seguinte ▶", command=self.pagina_seguinte)
        self.btn_seguinte.pack(side="right", padx=10)

    def atualizar_catalogo(self):
        """Limpa o ecrã, faz o fetch dos dados filtrados e desenha os novos cartões."""
        # 1. Limpar cartões antigos
        for widget in self.frame_catalogo.winfo_children():
            widget.destroy()
            
        # 2. Procurar dados na "Base de Dados"
        filmes, self.total_paginas = buscar_filmes_da_db( pesquisa=self.var_pesquisa.get(), genero=self.combo_genero.get(), ano=self.combo_ano.get(),
            pagina=self.pagina_atual,itens_por_pagina=self.itens_por_pagina )
        
        if self.total_paginas == 0:
           self.pagina_atual = 1
           self.lbl_pagina.config(text="Página 1 de 1")
        # Opcional: adicionar uma Label a dizer "Nenhum filme encontrado"
           return
        
        # Segurar a integridade da página atual caso os filtros reduzam os resultados
        if self.pagina_atual > self.total_paginas:
            self.pagina_atual = self.total_paginas
            return self.atualizar_catalogo()

        # 3. Renderizar os Filmes em Grid (Ex: 2 colunas x 2 linhas)
        for index, filme in enumerate(filmes):
            linha = index // 2
            coluna = index % 2
            
            # Contentor do Cartão do Filme
            cartao = ttk.Frame(self.frame_catalogo, relief="groove", padding=10)
            cartao.grid(row=linha, column=coluna, padx=15, pady=15, sticky="nsew")
            
            # Capa do Filme
            lbl_capa = ttk.Label(cartao, image=self.imagem_em_branco)
            # Se houvesse caminho de imagem real válido:
            if filme["capa"]:
    # Se for um caminho de ficheiro (String):
               img_pil = Image.open(filme["capa"])
    # Se for dados binários (Bytes), use a linha abaixo em vez da de cima:
              # img_pil = Image.open(io.BytesIO(filme["capa"]))
               img_pil = img_pil.resize((180, 150)) 
               img_tk = ImageTk.PhotoImage(img_pil)
               lbl_capa.config(image=img_tk)
               lbl_capa.image = img_tk       
            lbl_capa.pack(side="left", padx=10)
            
            frame_detalhes = ttk.Frame(cartao)
            frame_detalhes.pack(side="left", fill="both", expand=True)
     
            ttk.Label(frame_detalhes, text=filme["titulo"], font=("Arial", 12, "bold"), wraplength=250).pack(anchor="w", pady=2)
            ttk.Label(frame_detalhes, text=f"Género: {filme['genero']}", font=("Arial", 10)).pack(anchor="w", pady=2)
            ttk.Label(frame_detalhes, text=f"Ano: {filme['ano']}", font=("Arial", 10, "italic")).pack(anchor="w", pady=2)
            ttk.Label(frame_detalhes, text=f"Classificação: {filme['avaliacao']}", font=("Arial", 10, "italic")).pack(anchor="w", pady=2)
            ttk.Label(frame_detalhes, text=f"Preço: {filme['preco']}€", font=("Arial", 10, "italic")).pack(anchor="w", pady=2)
            card = tk.Frame(frame_detalhes, bg="white", padx=5, pady=20, bd=1, relief="solid")
            card.pack( padx=0,pady=10, fill="both",expand=True)
# Instancia o componente passando a nota, tamanho e fundo igual ao do card
            stars = StarRating(card, rating=filme['avaliacao'], star_size=30, bg="white")
            stars.pack(anchor="w", side="left")
            
            conn = sqlite3.connect("cinema_database.db")
            cursor = conn.cursor()
            cursor.execute("""SELECT EXISTS( SELECT 1 FROM Pagamentos WHERE id_cliente = ? AND id_filme = ?);""",(self.id_cliente,filme["id"],))
            resultado = cursor.fetchone()
            conn.close()

            if not resultado[0]:
              btn_comprar = ttk.Button(frame_detalhes, text="Comprar", cursor="hand2",command = lambda t=filme["titulo"], g=filme["genero"], a=filme["ano"], av=filme["avaliacao"], p=filme["preco"],id=filme["id"],c=self.id_cliente: abrir_checkout(t, g, a, av, p,c,id))
              btn_comprar.pack(fill="x")
            else:
              lbl_comprado = ttk.Label(frame_detalhes, text="Filme já comprado")
              lbl_comprado.pack(pady=5)

        # Configurar proporções da grid para expandirem igualmente
        self.frame_catalogo.grid_columnconfigure(0, weight=1)
        self.frame_catalogo.grid_columnconfigure(1, weight=1)
        self.frame_catalogo.grid_rowconfigure(0, weight=1)
        self.frame_catalogo.grid_rowconfigure(1, weight=1)

        # 4. Atualizar o estado dos controlos de paginação
        self.lbl_pagina.config(text=f"Página {self.pagina_atual} de {self.total_paginas}")
        self.btn_anterior.config(state="normal" if self.pagina_atual > 1 else "disabled")
        self.btn_seguinte.config(state="normal" if self.pagina_atual < self.total_paginas else "disabled")

    def resetar_e_atualizar(self):
        """Garante que ao mudar os filtros, a pesquisa volta à primeira página."""
        self.pagina_atual = 1
        self.atualizar_catalogo()

    def pagina_anterior(self):
        if self.pagina_atual > 1:
            self.pagina_atual -= 1
            self.atualizar_catalogo()

    def pagina_seguinte(self):
        if self.pagina_atual < self.total_paginas:
            self.pagina_atual += 1
            self.atualizar_catalogo()

