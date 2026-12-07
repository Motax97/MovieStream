import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3  # Substitui pelo teu conector de BD (ex: mysql.connector)
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from tkinter import ttk, messagebox,filedialog
from PIL import Image, ImageTk

def exportar_grafico(fig):
    # Abre a caixa de diálogo para escolher onde guardar o ficheiro
    ficheiro = filedialog.asksaveasfilename(
        defaultextension=".png",
        filetypes=[("Imagem PNG", "*.png"), ("Imagem JPEG", "*.jpg"), ("Todos os ficheiros", "*.*")]
    )
    if ficheiro:
        # Guarda a figura no caminho selecionado
        fig.savefig(ficheiro, bbox_inches='tight')

# --- Funções de Desenho de Gráficos ---

def desenhar_grafico(titulo, labels, valores):
    """Cria uma nova janela com o gráfico circular do Matplotlib."""
    if not valores:
        messagebox.showinfo("Sem Dados", "Não existem dados para gerar o gráfico.")
        return

    janela_grafico = tk.Toplevel()
    janela_grafico.title(titulo)
    #janela_grafico.geometry("600x500")
    logo_original = Image.open("fotos/cinema-movie-camera.webp")
    logo_resize = logo_original.resize((120, 120), Image.Resampling.LANCZOS)
    img_logo = ImageTk.PhotoImage(logo_resize)
    icon_resize = logo_original.resize((32, 32), Image.Resampling.LANCZOS)
    img_icon = ImageTk.PhotoImage(icon_resize)
    janela_grafico.iconphoto(False, img_icon)

    fig, ax = plt.subplots(figsize=(6, 4), dpi=100)

    ax.hist([nota for nota in valores],bins=[1,2,3,4,5],edgecolor="black", color="#3498db",alpha=0.7)
    ax.set_title(titulo)
    ax.set_xlabel("Classificação")
    ax.set_ylabel("Quantidade")
    ax.grid(axis="y", linestyle="--", alpha=0.7)

    canvas = FigureCanvasTkAgg(fig, master=janela_grafico)
    canvas.draw()
    canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

    # Botão para exportar opcional (podes ligar à tua função de exportação)
    btn_exportar = tk.Button(
        janela_grafico, text="Exportar Gráfico", 
        command=lambda: exportar_grafico(fig), # Exemplo simples
        bg="#008CBA", fg="white", font=("Arial", 10, "bold"), pady=8
    )
    btn_exportar.pack(side=tk.BOTTOM, pady=10)

    janela_grafico.mainloop()


# --- Consultas à Base de Dados e Lógica de Negócio ---

def abrir_janela_proveniencia_histograma(cursor):
    # Janela principal do filtro
    janela1 = tk.Toplevel()
    janela1.title("Filtrar Proveniência")
    #janela1.geometry("450x300")
    janela1.configure(bg="#f0f0f0")
    logo_original = Image.open("fotos/cinema-movie-camera.webp")
    logo_resize = logo_original.resize((120, 120), Image.Resampling.LANCZOS)
    img_logo = ImageTk.PhotoImage(logo_resize)
    icon_resize = logo_original.resize((32, 32), Image.Resampling.LANCZOS)
    img_icon = ImageTk.PhotoImage(icon_resize)
    janela1.iconphoto(False, img_icon)

    # 1. Carregar Regiões para a Combobox
    cursor.execute("SELECT descricao FROM Genero")
    generos = [row[0] for row in cursor.fetchall()]

    tk.Label(janela1, text="Selecione o Gênero:", bg="#f0f0f0", font=("Arial", 10)).grid(row=0, column=0, padx=20, pady=10, sticky="w")
    combo_genero = ttk.Combobox(janela1, values=generos, state="readonly")
    combo_genero.grid(row=0, column=1, padx=20, pady=10, sticky="ew")
    print(combo_genero.get())
    # Elementos da Região
    tk.Label(janela1, text="Selecione a Região (Opcional):", bg="#f0f0f0", font=("Arial", 10)).grid(row=1, column=0, padx=20, pady=10, sticky="w")
    combo_regiao = ttk.Combobox(janela1, values=[], state="readonly")
    combo_regiao.grid(row=1, column=1, padx=20, pady=10, sticky="ew")

    def atualizar_regiao(event):
        genero_sel = combo_genero.get()
        if genero_sel:
          query = """SELECT nome FROM Regiao"""
          cursor.execute(query)
          regioes = [row[0] for row in cursor.fetchall()]
          print(regioes)
          combo_regiao['values']= regioes
          combo_regiao.set('')

    combo_genero.bind("<<ComboboxSelected>>", atualizar_regiao)

    # Elementos do País (inicialmente vazios)
    tk.Label(janela1, text="Selecione o País (Opcional):", bg="#f0f0f0", font=("Arial", 10)).grid(row=2, column=0, padx=20, pady=10, sticky="w")
    combo_pais = ttk.Combobox(janela1, values=[], state="readonly")
    combo_pais.grid(row=2, column=1, padx=20, pady=10, sticky="ew")

    def atualizar_paises(event):
        """Atualiza a combobox de países com base na região selecionada."""
        regiao_sel = combo_regiao.get()
        query = """
            SELECT p.nome FROM Pais p 
            JOIN Regiao r ON p.id_regiao = r.id_regiao 
            WHERE r.nome = ?
        """
        cursor.execute(query, (regiao_sel,))
        paises = [row[0] for row in cursor.fetchall()]
        combo_pais['values'] = paises
        combo_pais.set('') # Limpa a seleção anterior do país

    # Vincula a mudança da região à atualização dos países
    combo_regiao.bind("<<ComboboxSelected>>", atualizar_paises)

    tk.Label(janela1, text="Selecione o Filme (Opcional):", bg="#f0f0f0", font=("Arial", 10)).grid(row=3, column=0, padx=20, pady=10, sticky="w")
    combo_filme = ttk.Combobox(janela1, values=[], state="readonly")
    combo_filme.grid(row=3, column=1, padx=20, pady=10, sticky="ew")

    def atualizar_filmes(event):
        pais_sel = combo_pais.get()
        genero_sel = combo_genero.get()
        if pais_sel:
            query ="""SELECT titulo FROM Filme f JOIN Genero g ON f.id_genero = g.id_genero WHERE g.descricao = ?"""
            cursor.execute(query,(genero_sel,))
            filmes = [row[0] for row in cursor.fetchall()]
            combo_filme['values'] = filmes
            combo_filme.set('')

    combo_pais.bind("<<ComboboxSelected>>", atualizar_filmes)

    def processar_filtro():
        genero_sel = combo_genero.get()
        regiao_sel = combo_regiao.get()
        pais_sel = combo_pais.get()
        filme_sel = combo_filme.get()

        if not genero_sel:
            messagebox.showwarning("Aviso", "Por favor, selecione pelo menos um Gênero.")

        if regiao_sel and pais_sel and filme_sel:
            query = f"""SELECT f.id_feedback,  f.classificacao AS Nota FROM Feedback f
                        JOIN Filme fa ON fa.id_filme = f.id_filme
                        JOIN Genero g ON g.id_genero = fa.id_genero
                        JOIN Cliente c ON c.id_cliente = f.id_cliente
                        JOIN Pais p ON p.id_pais = c.id_pais
                        WHERE fa.titulo = ?  AND p.nome = ?;"""
            cursor.execute(query, (filme_sel,pais_sel))
            dados = cursor.fetchall()

            labels = [row[0] for row in dados if row[1] > 0]
            valores = [row[1] for row in dados if row[1] > 0]
 
            janela1.destroy()
            desenhar_grafico(f"Distribuição de Feedbacks do filme {filme_sel} e {pais_sel}", labels, valores)

        elif regiao_sel and pais_sel:

            query = f"""
                SELECT f.id_feedback,  f.classificacao AS Nota FROM Feedback f
                        JOIN Filme fa ON fa.id_filme = f.id_filme
                        JOIN Genero g ON g.id_genero = fa.id_genero
                        JOIN Cliente c ON c.id_cliente = f.id_cliente
                        JOIN Pais p ON p.id_pais = c.id_pais
                        WHERE g.descricao = ?
                        AND p.nome = ?;"""
            cursor.execute(query, (genero_sel,pais_sel))
            dados = cursor.fetchall()

            labels = [row[0] for row in dados if row[1] > 0]
            valores = [row[1] for row in dados if row[1] > 0]
 
            janela1.destroy()
            desenhar_grafico(f"Distribuição de Feedbacks do género {genero_sel} e {pais_sel}", labels, valores)
        elif regiao_sel:
            query = f"""SELECT f.id_feedback,  f.classificacao AS Nota FROM Feedback f
                        JOIN Filme fa ON fa.id_filme = f.id_filme
                        JOIN Genero g ON g.id_genero = fa.id_genero
                        JOIN Cliente c ON c.id_cliente = f.id_cliente
                        JOIN Pais p ON p.id_pais = c.id_pais
                        JOIN Regiao r ON r.id_regiao = p.id_regiao
                        WHERE g.descricao = ?
                        AND r.nome = ?;"""         
            cursor.execute(query, (genero_sel,regiao_sel))
            dados = cursor.fetchall()

            labels = [row[0] for row in dados if row[1] > 0]
            valores = [row[1] for row in dados if row[1] > 0]
 
            janela1.destroy()
            desenhar_grafico(f"Distribuição de Feedbacks em {genero_sel} e {regiao_sel}", labels, valores)
 
        else:
            query_genero = """
                SELECT f.id_feedback, f.classificacao AS Nota
                               FROM Feedback f JOIN Filme fa ON fa.id_filme=f.id_filme JOIN Genero g ON g.id_genero=fa.id_genero WHERE g.descricao=? GROUP BY g.id_genero,f.id_feedback,f.classificacao;"""
    
            cursor.execute(query_genero, (genero_sel,))
            dados = cursor.fetchall()

            labels = [row[0] for row in dados if row[1] > 0]
            valores = [row[1] for row in dados if row[1] > 0]
 
            janela1.destroy()
            desenhar_grafico(f"Distribuição de Feedbacks em {genero_sel}", labels, valores)

    # Botão para Gerar o Gráfico
    btn_gerar = tk.Button(janela1, text="Gerar Gráfico", command=processar_filtro, bg="#008CBA", fg="white", font=("Arial", 10, "bold"))
    btn_gerar.grid(row=4, column=0, columnspan=2, pady=30, sticky="ew", padx=20)

    janela1.mainloop()

    janela1.mainloop()
