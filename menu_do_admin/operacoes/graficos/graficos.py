import sqlite3
import tkinter as tk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from tkinter import ttk, messagebox,filedialog
import matplotlib.pyplot as plt
from menu_do_admin.operacoes.graficos.proveniencia_circular import abrir_janela_proveniencia_circular
from menu_do_admin.operacoes.graficos.proveninencia_histograma import abrir_janela_proveniencia_histograma
from menu_do_admin.operacoes.graficos.proveniencia_pontos import abrir_janela_proveniencia_pontos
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


def executar_grafico(tipo_grafico):
        conn = sqlite3.connect('cinema_database.db')
        cursor = conn.cursor()
        x=[]
        y=[]
    
        if tipo_grafico=="Feedback Geral":
            cursor.execute("""SELECT f.id_feedback, f.classificacao AS Nota
                               FROM Feedback f JOIN Filme fa ON fa.id_filme=f.id_filme  GROUP BY f.id_feedback,f.classificacao;""")
            dados = cursor.fetchall()                 

            root = tk.Toplevel()
            root.title("Dashboard com Histograma")
            root.geometry("700x500")
            logo_original = Image.open("fotos/cinema-movie-camera.webp")
            logo_resize = logo_original.resize((120, 120), Image.Resampling.LANCZOS)
            img_logo = ImageTk.PhotoImage(logo_resize)
            icon_resize = logo_original.resize((32, 32), Image.Resampling.LANCZOS)
            img_icon = ImageTk.PhotoImage(icon_resize)
            root.iconphoto(False, img_icon)

            lbl_titulo = tk.Label(root, text="Visualizador de Dados", font=("Arial", 16, "bold"))
            lbl_titulo.pack(pady=10)

            canvas_frame = tk.Frame(root, bg="white", bd=2, relief=tk.SUNKEN)
            canvas_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            for widget in canvas_frame.winfo_children():
                widget.destroy()
            fig, ax = plt.subplots(figsize=(6, 4), dpi=100)

            ax.hist([nota[1] for nota in dados],bins=[1,2,3,4,5],edgecolor="black", color="#3498db",alpha=0.7)

            ax.set_title(f"Distribuição dos feedbacks (global)")
            ax.set_xlabel("Classificação")
            ax.set_ylabel("Quantidade")
            ax.grid(axis="y", linestyle="--", alpha=0.7)

            canvas = FigureCanvasTkAgg(fig, master=canvas_frame)
            canvas_draw_widget = canvas.get_tk_widget()
            canvas_draw_widget.pack(fill=tk.BOTH, expand=True)

            exportar = tk.Button(root, text="Exportar Gráfico", command=lambda:exportar_grafico(fig), bg="#4CAF50", fg="white", font=("Arial", 11, "bold"))
            exportar.pack(side=tk.BOTTOM, pady=10)

            canvas.draw()
               
        elif tipo_grafico=="Top 5 Receitas" or tipo_grafico=="variacao lucro":

            if tipo_grafico=="Top 5 Receitas":
               cursor.execute("SELECT f.titulo,SUM(t.preco_compra) as receita  FROM Filme f JOIN Transmissao t ON f.id_filme=t.id_filme GROUP BY f.titulo,f.id_filme ORDER BY receita DESC LIMIT 5;")
            else:
               cursor.execute("""SELECT m.mes_nome AS "Mês",COALESCE(SUM(t.preco_compra), 0) AS "Lucro Total"
                          FROM ( SELECT '01' AS mes_id, 'Janeiro' AS mes_nome UNION ALL
                                 SELECT '02', 'Fevereiro' UNION ALL
                                 SELECT '03', 'Março' UNION ALL
                                 SELECT '04', 'Abril' UNION ALL
                                 SELECT '05', 'Maio' UNION ALL
                                 SELECT '06', 'Junho' UNION ALL
                                 SELECT '07', 'Julho' UNION ALL
                                 SELECT '08', 'Agosto' UNION ALL
                                 SELECT '09', 'Setembro' UNION ALL
                                 SELECT '10', 'Outubro' UNION ALL
                                 SELECT '11', 'Novembro' UNION ALL
                                 SELECT '12', 'Dezembro' 
                                 ) m
                                 LEFT JOIN Transmissao t ON m.mes_id = strftime('%m', t.data_transmissao) AND strftime('%Y', t.data_transmissao) = '2026'
                                 GROUP BY m.mes_id, m.mes_nome
                                 ORDER BY m.mes_id;""")

            dados = cursor.fetchall()
            colunas = [col[0] for col in cursor.description]

            for i in dados:
                nome,lucro_total=i
                x.append(nome)
                y.append(float(lucro_total))

            janela = tk.Toplevel()
            janela.title("Gráfico de Barras no Tkinter")
            janela.geometry("700x400")
            logo_original = Image.open("fotos/cinema-movie-camera.webp")
            logo_resize = logo_original.resize((120, 120), Image.Resampling.LANCZOS)
            img_logo = ImageTk.PhotoImage(logo_resize)
            icon_resize = logo_original.resize((32, 32), Image.Resampling.LANCZOS)
            img_icon = ImageTk.PhotoImage(icon_resize)
            janela.iconphoto(False, img_icon)

            figura = Figure(figsize=(5, 4), dpi=100)
            grafico = figura.add_subplot(111)

            grafico.bar(x, y, color="blue")
            grafico.set_title('Os 5 filmes que geram mais receita' if tipo_grafico=="Top 5 Receitas" else "Variação do lucro da plataforma para o ano de 2026.")
            grafico.set_xlabel("Filmes" if tipo_grafico=="Top 5 Receitas" else "Mês")
            grafico.set_ylabel("Receita")

            exportar = tk.Button(janela, text="Exportar Gráfico", command=lambda:exportar_grafico(figura),
                     bg="#4CAF50", fg="white", font=("Arial", 11, "bold"))
            exportar.pack(side=tk.BOTTOM, pady=10)

            canvas = FigureCanvasTkAgg(figura, master=janela)
            canvas.draw()
            canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=1)

        elif tipo_grafico=="Proveniência Clientes":

                cursor.execute("""SELECT r.nome AS Regiao,CONCAT(ROUND(100.0 * CAST(COUNT(c.id_cliente) AS FLOAT)/ (SELECT COUNT(*) FROM Cliente), 2),'%')  AS 'proporção de utilizadores'
                          FROM Regiao r LEFT JOIN Pais p ON r.id_regiao = p.id_regiao LEFT JOIN Cliente c ON p.id_pais = c.id_pais GROUP BY r.id_regiao, r.nome;""")

                dados = cursor.fetchall()
                for i in dados:
                      nome,percentagem=i
                      x.append(nome)
                      y.append(float(percentagem.strip('%').replace(' ','')))

                janela = tk.Toplevel()
                janela.title("Proveniência dos clientes")
                janela.geometry("600x500")
                logo_original = Image.open("fotos/cinema-movie-camera.webp")
                logo_resize = logo_original.resize((120, 120), Image.Resampling.LANCZOS)
                img_logo = ImageTk.PhotoImage(logo_resize)
                icon_resize = logo_original.resize((32, 32), Image.Resampling.LANCZOS)
                img_icon = ImageTk.PhotoImage(icon_resize)
                janela.iconphoto(False, img_icon)
    
                fig, ax = plt.subplots()
                ax.pie(y, labels=x, autopct='%1.1f%%', startangle=90,)

                plt.title('Proveniência dos utilizadores')

                exportar = tk.Button(janela, text="Exportar Gráfico",  command=lambda:exportar_grafico(fig),
                bg="#4CAF50", fg="white", font=("Arial", 11, "bold"), pady=8 )
                exportar.pack(side=tk.BOTTOM, pady=10)

                canvas = FigureCanvasTkAgg(fig, master=janela)
                canvas.draw()
                canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

                janela.mainloop()
        elif tipo_grafico=="Lucro vs Visualizações":
            cursor.execute("""SELECT f.titulo as 'nome do filme',CONCAT(SUM(t.receita_filme), ' €') as 'receita gerada', visualizoes
                          FROM Filme f JOIN Produtora p ON f.id_produtora = p.id_produtora JOIN Pais pa ON pa.id_pais = p.id_pais
                          RIGHT JOIN ( SELECT id_filme, SUM(preco_compra) as receita_filme,COUNT(id_transmissao) as visualizoes
                          FROM Transmissao GROUP BY id_filme ) t ON f.id_filme = t.id_filme
                          GROUP BY f.titulo,visualizoes ORDER BY [receita gerada] DESC;""")

            dados = cursor.fetchall()
            for i in dados:
                *a,receita,visualizacao=i

                x.append(visualizacao)
                y.append(float(receita.strip('€')))

            root = tk.Toplevel()
            root.title("Visualização de Dados - Cinema")
            root.geometry("800x600")
            logo_original = Image.open("fotos/cinema-movie-camera.webp")
            logo_resize = logo_original.resize((120, 120), Image.Resampling.LANCZOS)
            img_logo = ImageTk.PhotoImage(logo_resize)
            icon_resize = logo_original.resize((32, 32), Image.Resampling.LANCZOS)
            img_icon = ImageTk.PhotoImage(icon_resize)
            root.iconphoto(False, img_icon)

            fig, ax = plt.subplots(figsize=(6, 4))

            ax.scatter(x, y, color='red', marker='o')
            ax.set_title('Relação custo vs visualização')
            ax.set_xlabel('Nº de Visualizações')
            ax.set_ylabel('Lucro')

            exportar = tk.Button(root, text="Exportar Gráfico",  command=lambda:exportar_grafico(fig),
            bg="#4CAF50", fg="white", font=("Arial", 11, "bold"), pady=8 )
            exportar.pack(side=tk.BOTTOM, pady=10)
            
            canvas = FigureCanvasTkAgg(fig, master=root)  
            canvas_widget = canvas.get_tk_widget()
            canvas_widget.pack(fill=tk.BOTH, expand=True)
            canvas.draw()
        elif tipo_grafico=="Filtragem Circular":
            abrir_janela_proveniencia_circular(cursor)
        elif tipo_grafico=="Filtragem histograma":
            abrir_janela_proveniencia_histograma(cursor)
        else:
            abrir_janela_proveniencia_pontos(cursor)
          

        
        

        
        
