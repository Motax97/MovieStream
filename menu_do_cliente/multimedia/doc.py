import tkinter as tk
from tkinter import ttk, scrolledtext, Canvas, filedialog, messagebox
import fitz  # PyMuPDF
import os
import io
from PIL import Image, ImageTk

# --- Variáveis de controlo do documento (Globais) ---
doc_atual = None
total_paginas = 0
pagina_atual_idx = 0  # Índice baseado em 0 (página 1 é index 0)
fator_zoom = 1.0  # 1.0 = 100% (baseado no DPI)

# --- Componentes da Interface (Globais para acesso fácil) ---
janela_doc = None
canvas = None
vbar = None
hbar = None
lbl_contador = None
btn_anterior = None
btn_seguinte = None

def abrir_visualizacao_documento(caminho_documento):
    global doc_atual, total_paginas, pagina_atual_idx, fator_zoom
    global janela_doc, canvas, vbar, hbar, lbl_contador, btn_anterior, btn_seguinte
    
    janela_doc = tk.Toplevel()
    janela_doc.title("Visualizar Documento")
    janela_doc.configure(bg="#2d2d2d")
    janela_doc.geometry("800x900")
    
    # Contentores principais
    frame_canvas = tk.Frame(janela_doc, bg="#2d2d2d")
    frame_canvas.pack(expand=True, fill="both", padx=10, pady=10)
    
    # Canvas e Barras de Rolagem
    canvas = tk.Canvas(frame_canvas, bg="#1e1e1e")
    vbar = tk.Scrollbar(frame_canvas, orient="vertical", command=canvas.yview)
    hbar = tk.Scrollbar(frame_canvas, orient="horizontal", command=canvas.xview)
    
    canvas.configure(yscrollcommand=vbar.set, xscrollcommand=hbar.set)
    
    # Layout do Canvas
    vbar.pack(side="right", fill="y")
    hbar.pack(side="bottom", fill="x")
    canvas.pack(side="left", expand=True, fill="both")
    
    # Carregar o Documento
    try:
        # Garante caminhos corretos e codificação em sistemas baseados em unix/windows
        caminho_normalizado = os.path.abspath(caminho_documento)
        doc_atual = fitz.open(caminho_normalizado)
        total_paginas = len(doc_atual)
        pagina_atual_idx = 0
        fator_zoom = 1.0
        
        # Interface de controlos (Botões e Indicadores)
        frame_controlos = tk.Frame(janela_doc, bg="#2d2d2d")
        frame_controlos.pack(side="bottom", fill="x", pady=5)
        
        # Botões de Zoom
        btn_zoom_out = tk.Button(frame_controlos, text="Zoom -", command=aplicar_zoom_out, bg="#3e3e3e", fg="white")
        btn_zoom_out.pack(side="left", padx=5)
        
        btn_zoom_in = tk.Button(frame_controlos, text="Zoom +", command=aplicar_zoom_in, bg="#3e3e3e", fg="white")
        btn_zoom_in.pack(side="left", padx=5)
        
        # Botões de Navegação
        btn_anterior = tk.Button(frame_controlos, text="Anterior", command=pagina_anterior, bg="#3e3e3e", fg="white")
        btn_anterior.pack(side="left", padx=5)
        
        lbl_contador = tk.Label(frame_controlos, text=f"Página: {pagina_atual_idx + 1} / {total_paginas}", bg="#2d2d2d", fg="white")
        lbl_contador.pack(side="left", padx=5)
        
        btn_seguinte = tk.Button(frame_controlos, text="Seguinte", command=pagina_seguinte, bg="#3e3e3e", fg="white")
        btn_seguinte.pack(side="left", padx=5)
        
        # Renderiza a primeira página
        renderizar_pagina()
        atualizar_botoes()
        
    except Exception as e:
        messagebox.showerror("Erro", f"Não foi possível abrir o documento:\n{str(e)}")
        janela_doc.destroy()

def renderizar_pagina():
    global doc_atual, pagina_atual_idx, fator_zoom, canvas
    if doc_atual is None:
        return
        
    # Carrega a página atual do PyMuPDF
    pagina = doc_atual.load_page(pagina_atual_idx)
    
    # Aplica a matriz de zoom
    matriz_zoom = fitz.Matrix(fator_zoom, fator_zoom)
    pix = pagina.get_pixmap(matrix=matriz_zoom)
    
    # Converte o pixmap para imagem compatível com o Tkinter
    #img_data = pix.tobytes("ppm")
   # img_pil = Image.open(io.BytesIO(img_data))
    img_original = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    foto_pagina = ImageTk.PhotoImage(img_original)
    
    # Limpa e desenha no canvas
    canvas.delete("all")
    
    # Define o tamanho da região de scroll com base na nova imagem zoomada
    canvas.configure(scrollregion=(0, 0, pix.width, pix.height))
    
    # Guarda a referência da imagem para evitar o Garbage Collector do Python
    canvas.image_ref = foto_pagina 
    
    # Desenha a página centrada ou no topo esquerdo (0,0)
    canvas.create_image(0, 0, anchor="nw", image=foto_pagina)

def atualizar_botoes():
    global pagina_atual_idx, total_paginas, btn_anterior, btn_seguinte, lbl_contador
    
    # Atualiza o texto do contador
    lbl_contador.config(text=f"Página: {pagina_atual_idx + 1} / {total_paginas}")
    
    # Validação do botão Anterior
    if pagina_atual_idx <= 0:
        btn_anterior.config(state="disabled")
    else:
        btn_anterior.config(state="normal")
        
    # Validação do botão Seguinte
    if pagina_atual_idx >= total_paginas - 1:
        btn_seguinte.config(state="disabled")
    else:
        btn_seguinte.config(state="normal")

def pagina_anterior():
    global pagina_atual_idx
    if pagina_atual_idx > 0:
        pagina_atual_idx -= 1
        renderizar_pagina()
        atualizar_botoes()

def pagina_seguinte():
    global pagina_atual_idx, total_paginas
    if pagina_atual_idx < total_paginas - 1:
        pagina_atual_idx += 1
        renderizar_pagina()
        atualizar_botoes()

def aplicar_zoom_in():
    global fator_zoom
    if fator_zoom < 4.0:  # Limite máximo de zoom (400%)
        fator_zoom += 0.2
        renderizar_pagina()

def aplicar_zoom_out():
    global fator_zoom
    if fator_zoom > 0.4:  # Limite mínimo de zoom (40%)
        fator_zoom -= 0.2
        renderizar_pagina()
