import tkinter as tk
from tkinter import messagebox
from menu_do_admin.menu_admin import menu
from tkinter import ttk
from PIL import Image, ImageTk
import time
from autenticacao.registo import abrir_janela_registo
from menu_do_cliente.menu_cliente import menu_cliente
import sqlite3

def abrir_loading(callback_menu,*args):
    # Cria a janela temporária de carregamento
    loading_win = tk.Tk()
    loading_win.title("A carregar...")
    loading_win.geometry("350x120")
    loading_win.configure(bg="#f4f6f9")  # Mantém o fundo escuro do teu tema
    loading_win.eval('tk::PlaceWindow . center') # Centraliza a janela no ecrã
    logo_original = Image.open("fotos/cinema-movie-camera.webp")
    logo_resize = logo_original.resize((120, 120), Image.Resampling.LANCZOS)
    img_logo = ImageTk.PhotoImage(logo_resize)
    icon_resize = logo_original.resize((32, 32), Image.Resampling.LANCZOS)
    img_icon = ImageTk.PhotoImage(icon_resize)
    loading_win.iconphoto(False, img_icon)

    
    estilo = ttk.Style()
    estilo.theme_use('clam')
    estilo.configure(
    "Custom.Horizontal.TProgressbar",
    troughcolor='#e0e0e0',  # Cor de fundo da barra de progresso
    background='#2ecc71',    # Cor do preenchimento (verde moderno)
    thickness=15             # Espessura da barra
    )
    # Texto informativo
    lbl_loading = tk.Label(
        loading_win, 
        text="A carregar...", 
        font=("Helvetica", 14, "bold"), 
        fg="#000000", 
        bg="#f4f6f9"
    )
    lbl_loading.pack(pady=(20, 10))

    label_percentagem = tk.Label(
    loading_win, 
    text="0%", 
    font=("Helvetica", 11), 
    bg="#f4f6f9", 
    fg="#000000"
    )
    label_percentagem.pack(pady=5)
    
    progress = ttk.Progressbar(loading_win, orient="horizontal", length=280, mode="determinate",style="Custom.Horizontal.TProgressbar")
    progress.pack(pady=5)
    
    # Função interna para simular o avanço da barra
    def atualizar_progresso(valor):
        if valor <= 100:
            progress['value'] = valor
            # Controla a velocidade da animação (30ms a cada passo de +2)
            loading_win.after(100, atualizar_progresso, valor + 5)
            label_percentagem.config(text=f"{valor}%")
        else:
            loading_win.destroy()  # Fecha a janela de loading
            callback_menu(*args)        # Abre o menu principal da aplicação
            
    atualizar_progresso(0)
    loading_win.mainloop()

def login(user,password):
    conn = sqlite3.connect('cinema_database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id_cliente,nome,email,passeword FROM Cliente WHERE email=? AND passeword=?",(user.get(),password.get(),))
    #cursor.execute("PRAGMA journal_mode=WAL;")
    dados = cursor.fetchall()

    if user.get()=="Admin" and password.get()=="Passe123":
        root.destroy()
        messagebox.showinfo("Sucesso", "Login efetuado com sucesso!")
        abrir_loading(menu)
    elif dados:
        id_cliente,nome,email,passe = dados[0]
        root.destroy()
        messagebox.showinfo("Sucesso", "Login efetuado com sucesso!")
        abrir_loading(menu_cliente,id_cliente)
    else:
        messagebox.showerror("Erro", "Utilizador ou palavra-passe incorretos.")

# Configuração da janela principal
root = tk.Tk()
root.title("Login de Utilizador")
root.geometry("400x580")
root.configure(bg="#F5F6F8")  # Fundo cinza claro e moderno

try:
    logo_original = Image.open("fotos/cinema-movie-camera.webp")
    # Redimensionar para o topo do login (ex: 120x120 pixels)
    logo_resize = logo_original.resize((120, 120), Image.Resampling.LANCZOS)
    img_logo = ImageTk.PhotoImage(logo_resize)
    # Criar um ícone menor específico para a barra de título (ex: 32x32)
    icon_resize = logo_original.resize((32, 32), Image.Resampling.LANCZOS)
    img_icon = ImageTk.PhotoImage(icon_resize)
    # Define o ícone customizado na barra de tarefas/janela
    root.iconphoto(False, img_icon)
    
except Exception as e:
    print(f"Erro ao carregar imagens .webp: {e}")
    img_logo = None

# Configuração de Estilos do TTK
style = ttk.Style()
style.theme_use("clam")  # Tema 'clam' permite maior personalização de cores

# Estilo para os Labels (Rótulos)
style.configure(
    "TLabel", 
    background="#F5F6F8", 
    foreground="#333333", 
    font=("Segoe UI", 11)
)
# Estilo para o Título Principal
style.configure(
    "Title.TLabel", 
    font=("Segoe UI", 20, "bold"), 
    foreground="#1A1A1A"
)
style.configure(
    "TEntry", 
    fieldbackground="#FFFFFF", 
    bordercolor="#CCCCCC", 
    lightcolor="#CCCCCC", 
    darkcolor="#CCCCCC",
    padding=8
)
style.configure(
    "Accent.TButton",
    background="#0066CC",
    foreground="#FFFFFF",
    font=("Segoe UI", 11, "bold"),
    padding=10,
    borderwidth=0
)
# Efeito de hover (passar o rato) no botão
style.map(
    "Accent.TButton",
    background=[("active", "#0052A3")]
)
# --- Elementos da Interface ---
# Espaçamento Superior (Margem)
lbl_margin = ttk.Label(root, text="")
lbl_margin.pack(pady=15)

lbl_titulo = ttk.Label(root, text="Movie Stream", style="Title.TLabel")
lbl_titulo.pack(pady=20)

if img_logo:
    logo_label = tk.Label(root, image=img_logo, bg="#1a1a24")
    logo_label.pack(pady=5)
else:
    # Fallback caso a imagem falhe
    tk.Label(root, text="🎬", font=("Arial", 48), bg="#1a1a24", fg="#00df89")

# Contentor para os campos (ajuda a alinhar à esquerda)
form_frame = tk.Frame(root, bg="#F5F6F8")
form_frame.pack(padx=40, fill="x")

lbl_user = ttk.Label(form_frame, text="Utilizador:")
lbl_user.pack(anchor="w", pady=(10, 5))

entry_user = ttk.Entry(form_frame, font=("Segoe UI", 11), style="TEntry")
entry_user.pack(fill="x", pady=(0, 15))

lbl_pass = ttk.Label(form_frame, text="Palavra-passe:")
lbl_pass.pack(anchor="w", pady=(10, 5))

entry_pass = ttk.Entry(form_frame, font=("Segoe UI", 11), show="*", style="TEntry")
entry_pass.pack(fill="x", pady=(0, 30))

btn_entrar = ttk.Button(form_frame, text="Entrar", style="Accent.TButton", cursor="hand2",command = lambda : login(entry_user,entry_pass))
btn_entrar.pack(fill="x")

# 1. Criar um mini-contentor para alinhar os textos lado a lado
lbl_registrar = ttk.Label(
    form_frame, 
    text="Não tem conta? Registe-se!", 
    foreground="#0066cc",  # Cor azul típica de link
    cursor="hand2",        # Cursor de mãozinha ao passar por cima
    font=("Segoe UI", 10, "underline") # Sublinhado para parecer um link
)
lbl_registrar.pack(anchor="w", pady=(10, 5))

# 4. Associar o evento de clique (Button-1) à função de abrir a janela
lbl_registrar.bind("<Button-1>", lambda event:abrir_janela_registo(root))


lbl_recuperar = ttk.Label(form_frame, text="Perdeu a palavra-passe? Recupere aqui!")
lbl_recuperar.pack(anchor="w", pady=(10, 5))

root.mainloop()
