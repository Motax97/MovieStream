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

    fig, ax = plt.subplots()
    ax.pie(valores, labels=labels, autopct='%1.1f%%', startangle=90)
    ax.axis('equal')  # Garante que o gráfico seja circular
    plt.title(titulo)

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

def abrir_janela_proveniencia_circular(cursor):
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
    cursor.execute("SELECT nome FROM Regiao")
    regioes = [row[0] for row in cursor.fetchall()]

    # Elementos da Região
    tk.Label(janela1, text="Selecione a Região:", bg="#f0f0f0", font=("Arial", 10)).grid(row=0, column=0, padx=20, pady=10, sticky="w")
    combo_regiao = ttk.Combobox(janela1, values=regioes, state="readonly")
    combo_regiao.grid(row=0, column=1, padx=20, pady=10, sticky="ew")

    # Elementos do País (inicialmente vazios)
    tk.Label(janela1, text="Selecione o País (Opcional):", bg="#f0f0f0", font=("Arial", 10)).grid(row=1, column=0, padx=20, pady=10, sticky="w")
    combo_pais = ttk.Combobox(janela1, values=[], state="readonly")
    combo_pais.grid(row=1, column=1, padx=20, pady=10, sticky="ew")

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

    def processar_filtro():
        regiao_sel = combo_regiao.get()
        pais_sel = combo_pais.get()

        if not regiao_sel:
            messagebox.showwarning("Aviso", "Por favor, selecione pelo menos uma Região.")
            return

        # CASO 1: Filtrar por País (Gráfico de Faixa Etária)
        if pais_sel:
            query = f"""
                SELECT '18-29' AS faixa UNION ALL SELECT '30-49' UNION ALL 
                SELECT '50-64' UNION ALL SELECT '65+'
            """
            # Nota: Ajusta esta query complexa conforme a sintaxe exata do teu banco de dados
            query_idades = f"""
                FROM ( {query} ) f
                CROSS JOIN Pais p
                LEFT JOIN Cliente c ON p.id_pais = c.id_pais AND f.faixa = 
                CASE 
                    WHEN CAST(strftime('%Y', 'now') - strftime('%Y', c.data_nascimento) AS INT) BETWEEN 18 AND 29 THEN '18-29'
                    WHEN CAST(strftime('%Y', 'now') - strftime('%Y', c.data_nascimento) AS INT) BETWEEN 30 AND 49 THEN '30-49'
                    WHEN CAST(strftime('%Y', 'now') - strftime('%Y', c.data_nascimento) AS INT) BETWEEN 50 AND 64 THEN '50-64'
                    WHEN CAST(strftime('%Y', 'now') - strftime('%Y', c.data_nascimento) AS INT) >= 65 THEN '65+'
                END
                WHERE p.nome = ? 
                GROUP BY p.nome, f.faixa
                HAVING COUNT(c.id_cliente) > 0
                ORDER BY p.nome, f.faixa
            """
            # Executa a contagem/percentagem para o país
            cursor.execute(f"SELECT f.faixa, COUNT(c.id_cliente) {query_idades}", (pais_sel,))
            dados = cursor.fetchall()
            
            labels = [row[0] for row in dados]
            valores = [row[1] for row in dados]
            
            janela1.destroy()
            desenhar_grafico(f"Faixa Etária em {pais_sel}", labels, valores)

        # CASO 2: Filtrar apenas por Região (Gráfico de Países)
        else:
            query_paises = """
                SELECT p.nome, COUNT(c.id_cliente) as numero
                FROM Regiao r
                LEFT JOIN Pais p ON r.id_regiao = p.id_regiao
                LEFT JOIN Cliente c ON p.id_pais = c.id_pais
                WHERE r.nome = ?
                GROUP BY p.nome ORDER BY numero DESC
            """
            cursor.execute(query_paises, (regiao_sel,))
            dados = cursor.fetchall()

            labels = [row[0] for row in dados if row[1] > 0]
            valores = [row[1] for row in dados if row[1] > 0]

            janela1.destroy()
            desenhar_grafico(f"Distribuição de Países em {regiao_sel}", labels, valores)

    # Botão para Gerar o Gráfico
    btn_gerar = tk.Button(janela1, text="Gerar Gráfico", command=processar_filtro, bg="#008CBA", fg="white", font=("Arial", 10, "bold"))
    btn_gerar.grid(row=2, column=0, columnspan=2, pady=30, sticky="ew", padx=20)

    janela1.mainloop()

    # Botão para Gerar o Gráfico
    btn_gerar = tk.Button(janela1, text="Gerar Gráfico", command=processar_filtro, bg="#008CBA", fg="white", font=("Arial", 10, "bold"))
    btn_gerar.grid(row=2, column=0, columnspan=2, pady=30, sticky="ew", padx=20)

    janela1.mainloop()
