import tkinter as tk
from tkinter import ttk, messagebox,filedialog
from PIL import Image, ImageTk
from ttkthemes import ThemedTk,ThemedStyle
import sqlite3
from menu_do_cliente.catalogo import CatalogoFilmesApp
from menu_do_cliente.pagamentos import TabelaDinamica
from menu_do_cliente.chat import ChatMessenger
#from notiff import AppNotificacao
from PIL import Image, ImageTk, ImageDraw
import os
import shutil

notificacoes_chat = 0
aba_chat_ativa = False


def menu_cliente(id_cliente):
  conn = sqlite3.connect('cinema_database.db')
  cursor = conn.cursor()
  cursor.execute("SELECT nome FROM Cliente WHERE id_cliente=?",(id_cliente,))
  dados=cursor.fetchone()
  nome=dados[0]
  conn.close()

  root = tk.Tk()
  root.title("Movie Stream - Sistema de Gestão de Cinema")
  #root = ThemedTk(theme='yaru')
  root.geometry("850x650")
  #root.minsize(600, 450)

  def gerar_avatar_padrao(tamanho=(150, 150)):
    """Desenha um avatar de utilizador padrão usando Pillow (já importado no teu código)."""
    img = Image.new("RGBA", tamanho, (230, 230, 230, 255)) # Fundo cinza claro
    draw = ImageDraw.Draw(img)
    
    w, h = tamanho
    cor_silhueta = (140, 140, 140, 255) # Cinza escuro
    
    # Cabeça (círculo)
    draw.ellipse([w*0.32, h*0.18, w*0.68, h*0.54], fill=cor_silhueta)
    # Corpo / Ombros (arco/círculo inferior)
    draw.pieslice([w*0.15, h*0.58, w*0.85, h*1.15], start=180, end=360, fill=cor_silhueta)
    
    return ImageTk.PhotoImage(img)


  def carregar_perfil():
    """Carrega os dados e a foto do cliente da base de dados e atualiza os botões."""
    conn = sqlite3.connect('cinema_database.db',timeout=10.0)
    cursor = conn.cursor()
    # Ajusta os nomes das colunas (nome, email, telefone, foto) conforme a tua tabela
    cursor.execute("SELECT nome, email, telefone, foto FROM Cliente WHERE id_cliente=?", (id_cliente,))
    dados = cursor.fetchone()
    conn.close()

    if dados:
        nome, email, telefone, caminho_foto = dados
        
        # Preenche os campos de texto
        entry_nome.delete(0, tk.END)
        entry_nome.insert(0, nome if nome else "")
        
        entry_email.delete(0, tk.END)
        entry_email.insert(0, email if email else "")
        
        entry_tel.delete(0, tk.END)
        entry_tel.insert(0, telefone if telefone else "")

        # Limpa os botões antigos da foto antes de recriar os corretos
        for widget in frame_botoes_foto.winfo_children():
            widget.destroy()

        # Verifica se existe foto associada e se o ficheiro existe no computador
        if caminho_foto and os.path.exists(caminho_foto):
            img = Image.open(caminho_foto).resize((150, 150), Image.Resampling.LANCZOS)
            foto_tk = ImageTk.PhotoImage(img)
            lbl_foto.config(image=foto_tk)
            lbl_foto.image = foto_tk # Guarda referência para o Tkinter não apagar

            # Botões para quando JÁ TEM foto
            ttk.Button(frame_botoes_foto, text="Editar Foto", command=selecionar_foto).pack(fill="x", pady=2)
            ttk.Button(frame_botoes_foto, text="Remover Foto", command=remover_foto).pack(fill="x", pady=2)
        else:
            # Gera o desenho padrão
            avatar_tk = gerar_avatar_padrao((150, 150))
            lbl_foto.config(image=avatar_tk)
            lbl_foto.image = avatar_tk

            # Botão para quando NÃO TEM foto
            ttk.Button(frame_botoes_foto, text="Inserir Foto", command=selecionar_foto).pack(fill="x", pady=2)

  def selecionar_foto():
    """Abre o explorador de ficheiros, guarda a foto numa pasta local e atualiza a BD."""
    caminho_origem = filedialog.askopenfilename( title="Selecionar Foto de Perfil", filetypes=[("Imagens", "*.png *.jpg *.jpeg *.webp *.avif")] )
    if caminho_origem:
        # Cria uma pasta 'fotos_perfil' para organizar as imagens guardadas
        os.makedirs("fotos_perfil", exist_ok=True)
        extensao = os.path.splitext(caminho_origem)[1]
        caminho_destino = f"fotos/fotos_perfil/cliente_{id_cliente}{extensao}"
        
        shutil.copy(caminho_origem, caminho_destino)

        conn = sqlite3.connect('cinema_database.db')
        cursor = conn.cursor()
        cursor.execute("UPDATE Cliente SET foto=? WHERE id_cliente=?", (caminho_destino, id_cliente))
        conn.commit()
        conn.close()

        carregar_perfil() # Atualiza a interface

  def remover_foto():
    """Remove a associação da foto na BD e volta ao desenho padrão."""
    conn = sqlite3.connect('cinema_database.db')
    cursor = conn.cursor()
    cursor.execute("UPDATE Cliente SET foto=NULL WHERE id_cliente=?", (id_cliente,))
    conn.commit()
    conn.close()

    carregar_perfil() # Volta a mostrar o avatar padrão e o botão "Inserir Foto"

  def guardar_dados_pessoais():
    """Guarda as alterações feitas nos campos Nome, Email e Telefone."""
    novo_nome = entry_nome.get().strip()
    novo_email = entry_email.get().strip()
    novo_tel = entry_tel.get().strip()

    if not novo_nome or not novo_email:
        messagebox.showwarning("Aviso", "O nome e o email são obrigatórios.")
        return

    conn = sqlite3.connect('cinema_database.db',timeout=10.0)
    cursor = conn.cursor()
    cursor.execute( "UPDATE Cliente SET nome=?, email=?, telefone=? WHERE id_cliente=?", (novo_nome, novo_email, novo_tel, id_cliente))
    conn.commit()
    conn.close()

    # Atualiza o nome do separador (tab) no notebook
    notebook.tab(aba_perfil, text=novo_nome)
    messagebox.showinfo("Sucesso", "Dados atualizados com sucesso!")

  def gerar_icone_notificacao(cor="red", tamanho=(12, 12)):
    """Gera uma imagem de um círculo colorido em memória para usar como ícone."""
    img = Image.new("RGBA", tamanho, (255, 255, 255, 0)) # Fundo transparente
    draw = ImageDraw.Draw(img)
    # Desenha um círculo preenchido
    draw.ellipse([0, 0, tamanho[0]-1, tamanho[1]-1], fill=cor)
    return ImageTk.PhotoImage(img)

# --- REORGANIZAÇÃO DO SEU CÓDIGO ---

# 1. Gerar o ícone (guarde a referência global para o Tkinter não apagar da memória)
  icone_chat = gerar_icone_notificacao("red")

  try:
    logo_original = Image.open("fotos/cinema-movie-camera.webp")
    logo_resize = logo_original.resize((120, 120), Image.Resampling.LANCZOS)
    img_logo = ImageTk.PhotoImage(logo_resize)
    icon_resize = logo_original.resize((32, 32), Image.Resampling.LANCZOS)
    img_icon = ImageTk.PhotoImage(icon_resize)
    root.iconphoto(False, img_icon)
    
  except Exception as e:
    print(f"Erro ao carregar imagens .webp: {e}")
    img_logo = None

  style = ThemedStyle(root)
  style.set_theme("breeze")
  style.configure("TNotebook.Tab", padding=[12, 5], font=("Helvetica", 10, "bold"))

# Criação das Abas (Tabs)
  notebook = ttk.Notebook(root)
  notebook.pack(expand=True, fill="both", padx=10, pady=10)

  aba_perfil = ttk.Frame(notebook)
  notebook.add(aba_perfil, text=f"{nome}")

  frame_conteudo = ttk.Frame(aba_perfil, padding=30)
  frame_conteudo.pack(expand=True)

# Título "O Meu Perfil" 
  ttk.Label(frame_conteudo, text="O Meu Perfil", font=("Helvetica", 18, "bold")).grid(row=0, column=0, columnspan=2, pady=(0, 20))

# Coluna Esquerda: Foto e Botões da Foto
  frame_esquerda = ttk.Frame(frame_conteudo)
  frame_esquerda.grid(row=1, column=0, padx=(0, 40), sticky="n")

  lbl_foto = ttk.Label(frame_esquerda, relief="solid", borderwidth=1)
  lbl_foto.pack(pady=(0, 10))

  frame_botoes_foto = ttk.Frame(frame_esquerda)
  frame_botoes_foto.pack(fill="x")

# Coluna Direita: Formulário de Dados Pessoais
  frame_direita = ttk.Frame(frame_conteudo)
  frame_direita.grid(row=1, column=1, sticky="n")

# Campo Nome
  ttk.Label(frame_direita, text="Nome:", font=("Helvetica", 10, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 2))
  entry_nome = ttk.Entry(frame_direita, width=35, font=("Helvetica", 11))
  entry_nome.grid(row=1, column=0, pady=(0, 15))

# Campo Email
  ttk.Label(frame_direita, text="Email:", font=("Helvetica", 10, "bold")).grid(row=2, column=0, sticky="w", pady=(0, 2))
  entry_email = ttk.Entry(frame_direita, width=35, font=("Helvetica", 11))
  entry_email.grid(row=3, column=0, pady=(0, 15))

# Campo Telefone
  ttk.Label(frame_direita, text="Telefone:", font=("Helvetica", 10, "bold")).grid(row=4, column=0, sticky="w", pady=(0, 2))
  entry_tel = ttk.Entry(frame_direita, width=35, font=("Helvetica", 11))
  entry_tel.grid(row=5, column=0, pady=(0, 20))

  ttk.Label(frame_direita, text="Palavra-passe:", font=("Helvetica", 10, "bold")).grid(row=6, column=0, sticky="w", pady=(0, 2))
  entry_passe = ttk.Entry(frame_direita, width=35, font=("Helvetica", 11))
  entry_passe.grid(row=5, column=0, pady=(0, 20))

# Botão Salvar Alterações
  btn_salvar = ttk.Button(frame_direita, text="Guardar Alterações", command=guardar_dados_pessoais)
  btn_salvar.grid(row=6, column=0, sticky="e")

  carregar_perfil()
#----------------------------------------------------------
  aba_consulta = ttk.Frame(notebook)
  notebook.add(aba_consulta, text="Consulta")
  CatalogoFilmesApp(aba_consulta,id_cliente)

#-------------------------------------------------------------
  aba_pagamentos = ttk.Frame(notebook)
  notebook.add(aba_pagamentos, text="Pagamentos")
  tabela = TabelaDinamica(aba_pagamentos, db_path='cinema_database.db', query=f"SELECT p.id_pagamento,f.id_filme,f.titulo,g.descricao,p.data_pagamento,p.preco FROM Pagamentos p JOIN Filme f ON f.id_filme = p.id_filme JOIN Genero g ON g.id_genero = f.id_genero WHERE id_cliente = {id_cliente}")
  tabela.pack(fill="both", expand=True)
  aba_pagamentos.nametowidget(".").bind("<<PagamentoConfirmado>>", lambda event: tabela.carregar_dados_sqlite())
  
#-------------------------------------------------------------
  aba_chat = ttk.Frame(notebook)
  notebook.add(aba_chat, text=f"Chat {notificacoes_chat}",image=icone_chat, compound="left")

  chat = ChatMessenger(aba_chat, id_utilizador=id_cliente, id_destinatario=365)
  chat.pack(fill="both", expand=True)

  def incrementar_notificacao(event=None):
    """Função chamada sempre que o outro ficheiro disparar um evento de nova mensagem."""
    global notificacoes_chat
    # Só incrementa se o utilizador NÃO estiver ativamente a olhar para o chat
    if not aba_chat_ativa:
        notificacoes_chat += 1
        # Atualiza o texto da aba para mostrar o contador
        notebook.tab(aba_chat, text=f"Chat ({notificacoes_chat})",image=icone_chat, compound="left")

  def ao_mudar_de_aba(event):
    """Deteta qual a aba selecionada no Notebook."""
    global notificacoes_chat, aba_chat_ativa
    
    # Obtém o widget da aba atualmente selecionada
    aba_selecionada = notebook.nametowidget(notebook.select())
    
    if aba_selecionada == aba_chat:
        aba_chat_ativa = True
        #chat.marcar_mensagens_como_lidas(chat.id_destinatario,chat.id_utilizador)
        notificacoes_chat = 0
        # Restaura o texto original da aba ao clicar nela
        notebook.tab(aba_chat, text="Chat")
    else:
        aba_chat_ativa = False

  notebook.bind("<<NotebookTabChanged>>", ao_mudar_de_aba)
  root.bind("<<NovaMensagem>>", incrementar_notificacao)
  root.mainloop()