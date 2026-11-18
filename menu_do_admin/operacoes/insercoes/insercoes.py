import sqlite3
import ast
import random
import tkinter as tk
from tkinter import ttk, messagebox,filedialog
from datetime import datetime, timedelta
from tkcalendar import DateEntry
from ttkthemes import ThemedStyle
from menu_do_admin.operacoes.insercoes.indicativos import obter_indicativo
from menu_do_admin.operacoes.insercoes.gerar_dados import inserir_feedbacks,inserir_transmissoes,gerar_registos_filme_ator
from PIL import Image, ImageTk
import os
import shutil

"""
def acao_do_botao():
    global dados_imagem_global

    resultado = carregar_imagem()

    if resultado:
        dados_imagem_global = resultado
        messagebox.showinfo(
            "Sucesso", "Imagem carregada na memória com sucesso!"
        )

    return resultado

def carregar_imagem():

    caminho_imagem = filedialog.askopenfilename(
        title="Selecionar Imagem",
        filetypes=[("Imagens", "*.jpg *.jpeg *.png *.bmp")],
    )

    if caminho_imagem:
        try:
            with open(caminho_imagem, "rb") as file:
                dados_binarios = file.read()
            return dados_binarios
        except Exception as e:
            messagebox.showerror(
                "Erro", f"Não foi possível ler a imagem: {e}"
            )
            return None
    return None
"""

PASTA_VIDEOS = "videos/Videos_aplicacao"

if not os.path.exists(PASTA_VIDEOS):
    os.makedirs(PASTA_VIDEOS)

def carregar_video():
    caminho_original = filedialog.askopenfilename(
        title="Selecionar Vídeo",
        filetypes=[("Vídeos", "*.mp4 *.avi *.mov *.mkv")]
    )
    
    if caminho_original:
        try:
            # Extrai o nome do ficheiro (ex: "trailer.mp4")
            nome_ficheiro = os.path.basename(caminho_original)
            
            # Define o novo caminho completo dentro da pasta do projeto
            caminho_destino = os.path.join(PASTA_VIDEOS, nome_ficheiro)
            
            # Copia o ficheiro físico para a pasta de destino
            shutil.copy2(caminho_original, caminho_destino)
            
            # Retorna o caminho relativo para ser guardado na base de dados
            return caminho_destino
            
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível salvar o vídeo: {e}")
            return None
            
    return None

dados_video_global = None

def acao_botao_video():
    global dados_video_global
    
    resultado = carregar_video()
    
    if resultado:
        dados_video_global = resultado
        messagebox.showinfo(
            "Sucesso",
            f"Vídeo guardado em '{resultado}' com sucesso!\nPronto para registar na Base de Dados."
        )
        
    return resultado


PASTA_UPLOADS = "fotos//imagens_aplicacao"

# Cria a pasta automaticamente se ela não existir
if not os.path.exists(PASTA_UPLOADS):
    os.makedirs(PASTA_UPLOADS)

def carregar_imagem():
    # Abre o diálogo para selecionar o ficheiro original
    caminho_original = filedialog.askopenfilename(
        title="Selecionar Imagem",
        filetypes=[("Imagens", "*.jpg *.jpeg *.png *.bmp")]
    )
    
    if caminho_original:
        try:
            # Extrai o nome do ficheiro (ex: "foto.jpg")
            nome_ficheiro = os.path.basename(caminho_original)
            
            # Define o novo caminho completo dentro da pasta do projeto
            caminho_destino = os.path.join(PASTA_UPLOADS, nome_ficheiro)
            
            # Copia o ficheiro físico para a pasta de destino
            shutil.copy2(caminho_original, caminho_destino)
            
            # Retorna o caminho relativo para ser guardado como TEXTO na base de dados
            return caminho_destino
            
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível salvar a imagem: {e}")
            return None
    return None

def acao_do_botao():
    global dados_imagem_global # Guardará o caminho do ficheiro (string) e não os bytes binários
    
    resultado = carregar_imagem()
    
    if resultado:
        dados_imagem_global = resultado
        messagebox.showinfo(
            "Sucesso", 
            f"Imagem guardada em '{resultado}' com sucesso!\nPronta para registar na Base de Dados."
        )
    
    return resultado
def inserir_registos(tabela):
    root = tk.Toplevel()
    root.title("Movie Stream - Sistema de Gestão de Cinema")
    #root.geometry("500x550")
    root.configure(bg="#f0f0f0")
    root.resizable(False, False)
    logo_original = Image.open("fotos/cinema-movie-camera.webp")
    logo_resize = logo_original.resize((120, 120), Image.Resampling.LANCZOS)
    img_logo = ImageTk.PhotoImage(logo_resize)
    icon_resize = logo_original.resize((32, 32), Image.Resampling.LANCZOS)
    img_icon = ImageTk.PhotoImage(icon_resize)
    root.iconphoto(False, img_icon)

    style = ThemedStyle(root)
    style.set_theme("breeze")

    style.configure("TEntry",fieldbackground="white", bordercolor="#ccc", lightcolor="#ccc", darkcolor="#ccc",padding=6)
    style.configure("TCombobox",fieldbackground="#",bordercolor="#ccc",padding=6)
    #style.configure("Botao.TButton",background="#2ecc71",foreground="#2ecc71",font=("Segoe UI", 10, "bold"),padding=10)
    
    conn = sqlite3.connect("cinema_database.db", timeout=10.0)
    cursor = conn.cursor()
    
    aba_inserir = tk.Frame(root, bg="#f0f0f0")
    aba_inserir.pack(pady=10, padx=10, fill="both", expand=True)

    def atualizar_indicativo(event):
       pais_selecionado = combo_pais.get()
       indicativo = obter_indicativo(pais_selecionado)
       entry_telemovel.delete(0, tk.END)
       entry_telemovel.insert(0, f"{indicativo} ")
       entry_telemovel.focus()

    label_nome = tk.Label(aba_inserir,text=f"Insira o nome {'do Cliente' if tabela=='Cliente' else 'do Filme' if tabela=='Filme' else 'do Ator' if  tabela=='Ator' else 'da Produtora'}", bg="#f0f0f0", font=("Arial", 10))
    label_nome.grid(row=0, column=0, padx=20, pady=(20, 5), sticky="w")

    entry_nome = ttk.Entry(aba_inserir, style="TEntry", width=30, font=("Arial", 10))
    entry_nome.grid(row=0, column=1, padx=20, pady=(20, 5), sticky="w")

    if tabela == "Cliente" or tabela == "Produtora" or tabela == "Ator":

      cursor.execute("SELECT nome FROM Pais")
      paises = [row[0] for row in cursor.fetchall()]

      tk.Label(aba_inserir, text="Selecione o país:",bg="#f0f0f0", font=("Arial", 10)).grid(row=2, column=0, padx=20, pady=(20,5), sticky="w")
      combo_pais = ttk.Combobox(aba_inserir, values=list(paises))
      combo_pais.grid(row=2, column=1, columnspan=2, padx=20, pady=(20,5), sticky="ew")
      if paises: combo_pais.current(0) 
  
      if tabela == "Cliente" or tabela == "Produtora":

        label_email = tk.Label(aba_inserir, text="Insira o email:", bg="#f0f0f0", font=("Arial", 10)).grid(row=1, column=0, padx=20, pady=(20, 5), sticky="w")
        
        entry_email = ttk.Entry(aba_inserir, style="TEntry",width=30, font=("Arial", 10))
        entry_email.grid(row=1, column=1, padx=20, pady=(20, 5), sticky="w")

        combo_pais.bind("<<ComboboxSelected>>", atualizar_indicativo)

        tk.Label(aba_inserir, text="Insira o número de telemóvel:",bg="#f0f0f0", font=("Arial", 10)).grid(row=3, column=0, padx=20, pady=(20,5), sticky="w")

        v_cmd = root.register(validar_telemovel)
        entry_telemovel = ttk.Entry(aba_inserir,style="TEntry",width=30, validate="key", validatecommand=(v_cmd, '%P'))
        entry_telemovel.grid(row=3, column=1, padx=20, pady=(20,5),sticky="w")

      lbl_data = tk.Label(aba_inserir, text="Insira a data:", bg="#FBFBFB", font=("Arial", 10))
      lbl_data.grid(row=4, column=0, padx=20, pady=(20, 5), sticky="w")

      entry_data = DateEntry (aba_inserir,  font=("Segoe UI", 10),background="#0078d4", foreground="white", headersbackground="#f5f5f7",  headersforeground="#333333", selectbackground="#0078d4", selectforeground="white", bordercolor="#ccc", normalbackground="white", normalforeground="#333333",  weekendbackground="#f9f9f9",  weekendforeground="#333333", date_pattern="yyyy-mm-dd")
      entry_data.grid(row=4, column=1, padx=20, pady=(20, 5), sticky="w") 

    else:
       label_duracao = tk.Label(aba_inserir, text="Duração (em minutos):", bg="#F0F0F0", font=("Arial", 10)).grid(row=1, column=0, padx=20, pady=(20, 5), sticky="w")
    
       spin_duracao = ttk.Spinbox(aba_inserir, from_=0, to=500, increment=1, width=28, font=("Arial", 10))
       spin_duracao.grid(row=1, column=1, padx=20, pady=(20, 5), sticky="w")
       spin_duracao.set(0) 

       label_ano = tk.Label(aba_inserir, text="Ano de Lançamento:", bg="#F0F0F0", font=("Arial", 10)).grid(row=2, column=0, padx=20, pady=(20, 5), sticky="w")
    
       spin_ano = ttk.Spinbox(aba_inserir, from_=1890, to=2100, increment=1, width=28, font=("Arial", 10))
       spin_ano.grid(row=2, column=1, padx=20, pady=(20, 5), sticky="w")
       spin_ano.set(2026)

       cursor.execute("SELECT id_genero,descricao FROM Genero ORDER BY id_genero")
       generos = [f"{row[0]} - {row[1]}" for row in cursor.fetchall()]
        
       genero_pack = tk.Label(aba_inserir, text=" Selecione o género:", bg="#f0f0f0",font=("Arial", 10))
       genero_pack.grid(row=4, column=0, padx=20, pady=(15, 5), sticky="w")
        
       entry_genero = ttk.Combobox(aba_inserir,values=generos)
       entry_genero.grid(row=4, column=1, padx=20, pady=(15, 5), sticky="w")
        
       cursor.execute("SELECT id_produtora,nome FROM Produtora ORDER BY id_produtora")
       produtoras = [f"{row[0]} - {row[1]}" for row in cursor.fetchall()]
   
       produtora_pack = tk.Label(aba_inserir, text=" Selecione a produtora:", bg="#f0f0f0",font=("Arial", 10)).grid(row=5, column=0, padx=20, pady=(15, 5), sticky="w")
        
       entry_produtora = ttk.Combobox(aba_inserir,values=produtoras)
       entry_produtora.grid(row=5, column=1, padx=20, pady=(15, 5), sticky="w")

       label_preco = tk.Label(aba_inserir, text="Preço:", bg="#F0F0F0", font=("Arial", 10))
       label_preco.grid(row=6, column=0, padx=20, pady=(20, 5), sticky="w")
    
       spin_preco = ttk.Spinbox(aba_inserir, from_=0.00, to=500.00, increment=0.01, width=28, font=("Arial", 10))
       spin_preco.set(0.00) 
       spin_preco.grid(row=6, column=1, padx=20, pady=(20, 5), sticky="w")

       botao_importar = ttk.Button(aba_inserir, text="Importar Imagem", command=acao_do_botao)
       botao_importar.grid(row=7, column=0, columnspan=2, padx=20, sticky="ew")

       btn_video = ttk.Button(aba_inserir, text="Carregar Vídeo", command=acao_botao_video)
       btn_video.grid(row=8, column=0, columnspan=2, padx=20,sticky="ew")
        
       dados_binarios = acao_do_botao()
       video = acao_botao_video()
  
    def executar_insert(tabela):
            nome = entry_nome.get()

            if tabela != "Filme":
              pais = combo_pais.get()
              data = entry_data.get()

              if tabela == "Cliente" or tabela == "Produtora":
                 telemovel = entry_telemovel.get()
                 email = entry_email.get()
                 if not nome or not telemovel or not email or not data:
                   messagebox.showwarning("Aviso", "Por favor, preencha todos os campos!")
                   return

                 if tabela == "Cliente":
                   if not verificar_maioridade(data): 
                     messagebox.showwarning("Aviso","Tem de ter pelo menos 18 anos!")
                     return
              else:
                if not nome:
                  messagebox.showwarning("Aviso", "Por favor, preencha todos os campos!")
                  return 

              cursor.execute("SELECT id_pais FROM Pais WHERE nome = ?", (pais,))
              res = cursor.fetchone()
              id_pais = res[0] if res else None
            else:
                duracao = spin_duracao.get()
                ano = spin_ano.get()
                genero = entry_genero.get().split('-')[0] 
                produtora = entry_produtora.get().split('-')[0]
                preco = spin_preco.get()
                
                if not nome or not duracao or not ano or not preco:
                  messagebox.showwarning("Aviso", "Por favor, preencha todos os campos!")
                  return
                cursor.execute("SELECT data_fundacao FROM Produtora WHERE id_produtora = ?",(produtora,))
                res = cursor.fetchone()
                data_obj = datetime.strptime(res[0], "%Y-%m-%d")
                ano_produtora = data_obj.year
                if int(ano) < int(ano_produtora):
                  messagebox.showwarning("Aviso","O filme é mais antigo do que a produtora!")
                  return
            try:
                if tabela == "Cliente":
                     cursor.execute("""INSERT INTO Cliente (nome, email, telefone, data_nascimento,id_pais, estado) VALUES (?, ?, ?, ?, ?, ?)""",(nome, email, telemovel,data, id_pais, "Ativo"))
                elif tabela == "Produtora":
                     cursor.execute(""" INSERT INTO Produtora (nome, id_pais, data_fundacao, telefone, email) VALUES ( ?, ?, ?, ?, ?)""", (nome,id_pais,data,telemovel,email))
                elif tabela == "Ator":
                     
                     cursor.execute( "INSERT INTO Ator (nome, data_nascimento,id_pais) VALUES (?, ?, ?)",(nome,data, id_pais))
                else:
                     cursor.execute(""" INSERT INTO Filme (titulo, ano,duracao,id_genero,id_produtora,preco,capa,video)  VALUES (?, ?, ?, ?, ?, ?,?,?) """, (nome, int(ano),int(duracao),int(genero),int(produtora),float(preco),dados_binarios,video))
                conn.commit()
                messagebox.showinfo("Sucesso", f"{tabela} adicionado manualmente com sucesso!")
                root.destroy()
                conn.close()

            except sqlite3.Error as err:  messagebox.showerror("Erro de Base de Dados", f"Ocorreu um erro: {err}")

    btn_inserir = ttk.Button(aba_inserir, text=f"Registar {'Ator' if tabela=='Ator' else 'Filme' if tabela=='Filme' else 'Cliente' if tabela =='Cliente' else 'Produtora'}",style="Botao.TButton",command=lambda:executar_insert(tabela))
    btn_inserir.grid(row=9, column=0, columnspan=2, padx=20, pady=30, sticky="ew")
    root.mainloop()

def verificar_maioridade(data_nascimento_str, formato="%Y-%m-%d"):
    data_nascimento = datetime.strptime(data_nascimento_str, formato)
    try:
        data_maioridade = data_nascimento.replace(year=data_nascimento.year + 18)
    except ValueError:
        data_maioridade = data_nascimento.replace(month=2, day=28, year=data_nascimento.year + 18)
    
    return datetime.today() >= data_maioridade

def validar_telemovel(texto_futuro):
    return len(texto_futuro) <= 20