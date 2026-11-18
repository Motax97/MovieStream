import tkinter as tk
from PIL import Image, ImageTk
import os
from tkinter import ttk,scrolledtext, Canvas,simpledialog, messagebox, filedialog
import shutil

def abrir_visualizacao_imagem(caminho_imagem):

     janela_img = tk.Toplevel()
     janela_img.title("Visualizar Imagem")
     janela_img.configure(bg="#2d2d2d")  # Ajuste a cor conforme o seu tema
     extensao = os.path.splitext(caminho_imagem)[1].lower()
     try:
        if extensao == ".pdf":
            # --- LÓGICA PARA PDF ---
            # Abre o PDF e extrai a primeira página como imagem
            doc = fitz.open(caminho_imagem)
            pagina = doc.load_page(0)  # Carrega a página 1 (índice 0)
            pix = pagina.get_pixmap(dpi=150) # Renderiza a página
            
            # Converte os bytes do PyMuPDF para uma imagem PIL
            img_original = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            doc.close()
        else:
        # 2. Carregar a imagem em tamanho maior/original
            img_original = Image.open(caminho_imagem)
        # Opcional: Redimensionar apenas se for demasiado grande para o ecrã
        img_original.thumbnail((800, 600))
        foto_grande = ImageTk.PhotoImage(img_original)
        # Criar o Label para mostrar a imagem grande
        lbl_foto = tk.Label(janela_img, image=foto_grande, bg="#2d2d2d")
        lbl_foto.image = ( foto_grande  )
        lbl_foto.pack(padx=20, pady=10)

     except Exception as e:
        tk.Label(
            janela_img, text=f"Erro ao carregar: {e}", fg="red", bg="#2d2d2d"
        ).pack(padx=20, pady=20)
        return

    # 3. Função para descarregar (guardar) a imagem
     def descarregar_imagem():
        # Extrai a extensão original do ficheiro (.png, .jpg, etc.)
        _, extensao = os.path.splitext(caminho_imagem)

        local_destino = filedialog.asksaveasfilename(
            defaultextension=extensao,
            filetypes=[("Ficheiro Original", f"*{extensao}")],
            initialfile=os.path.basename(caminho_imagem),
        )

        if local_destino:
            try:
                shutil.copy(caminho_imagem, local_destino)
                messagebox.showinfo("Sucesso", "Imagem guardada com sucesso!")
            except Exception as e:
                messagebox.showerror("Erro", f"Não foi possível guardar: {e}")

    # 4. Botão de Download na janela de visualização
     btn_download = tk.Button( janela_img, text="Descarregar Imagem", command=descarregar_imagem, bg="#4CAF50", fg="white", font=("Segoe UI", 10, "bold"),)
     btn_download.pack(pady=10)