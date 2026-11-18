import sqlite3
import tkinter as tk
import os
import ttkbootstrap as tb
from tkinter import ttk, messagebox,filedialog
from menu_do_admin.operacoes.relatorios import gerar_relatorio,criar_logo_cinema
from menu_do_admin.operacoes.graficos.graficos import executar_grafico
from menu_do_admin.operacoes.consultas import executar_consulta
from menu_do_admin.operacoes.atualizar import atualizar_dados,remover_dados
from menu_do_admin.operacoes.insercoes.importar_dados import executar_inserir
from PIL import Image, ImageTk
from ttkthemes import ThemedTk
from ttkthemes import ThemedStyle
import sys
#from criar_bd import inserir_generos,inserir_paises,inserir_regioes,criar_tabelas
#conn = sqlite3.connect('cinema_database.db')
#cursor = conn.cursor()
#criar_tabelas('cinema_database.db')

def menu():

  def fechar_app():
    root.destroy()  # Fecha a janela do Tkinter
    sys.exit()


  def atualizar_tabelas(event=None):
    if combo_metodo.get() == "Gerar novos dados":
        combo_tabela['values'] = ("Transmissao","Feedback","Filme_Ator")
    else:
        combo_tabela['values'] = ("Cliente", "Filme", "Ator", "Produtora")
    
    combo_tabela.current(0)

  root = tk.Tk()
  root.title("Movie Stream - Sistema de Gestão de Cinema")
  #root = ThemedTk(theme='yaru')
  #root.geometry("800x650")
  #root.minsize(600, 450)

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

# Estilo para melhorar o visual
  style = ThemedStyle(root)
  style.set_theme("breeze")
  style.configure("TNotebook.Tab", padding=[12, 5], font=("Helvetica", 10, "bold"))

# Criação das Abas (Tabs)
  notebook = ttk.Notebook(root)
  notebook.pack(expand=True, fill="both", padx=10, pady=10)
# ----------------------------------------------------
# ABA 1: INSERIR DADOS
  aba_inserir = ttk.Frame(notebook)
  notebook.add(aba_inserir, text="📥 Inserir Dados")

  lbl_metodo = ttk.Label(aba_inserir, text="1. Selecione o Método de Inserção:", font=("Helvetica", 11, "bold"))
  lbl_metodo.pack(anchor="w", padx=20, pady=(15, 5))

  combo_metodo = ttk.Combobox(aba_inserir, values=["Importar de um ficheiro", "Inserir manualmente", "Gerar novos dados"], state="readonly", width=30)
  combo_metodo.current(0)
  combo_metodo.pack(anchor="w", padx=20, pady=5)

  lbl_tabela = ttk.Label(aba_inserir, text="2. Selecione a Tabela de Destino:", font=("Helvetica", 11, "bold"))
  lbl_tabela.pack(anchor="w", padx=20, pady=(15, 5))

  combo_tabela = ttk.Combobox(aba_inserir, state="readonly", width=30)
  combo_tabela.pack(anchor="w", padx=20, pady=5)

  combo_metodo.bind("<<ComboboxSelected>>", atualizar_tabelas)
  atualizar_tabelas()

  btn_confirmar_inserir = ttk.Button(aba_inserir, text="Confirmar Inserção", command=lambda: executar_inserir(combo_metodo.get(), combo_tabela.get()))
  btn_confirmar_inserir.pack(anchor="w", padx=20, pady=25)
# ----------------------------------------------------
# ABA 2: GERAR GRÁFICOS
  aba_graficos = ttk.Frame(notebook)
  notebook.add(aba_graficos, text="📊 Gráficos")

  lbl_graficos = ttk.Label(aba_graficos, text="Selecione o gráfico que pretende gerar:", font=("Helvetica", 11, "bold"))
  lbl_graficos.pack(anchor="w", padx=20, pady=15)

  opcoes_graficos = [("Histogramas com a distribuição de feedbacks (global)", "Feedback Geral"), ("Gráfico de barras dos 5 filmes que geraram mais receitas", "Top 5 Receitas"),
                   ("Gráfico circular com a proveniência dos clientes (global)", "Proveniência Clientes"),("Gráfico de correlação Lucro vs Visualizações por filme (global)", "Lucro vs Visualizações"),
                   ("Gráfico circular com a proveniência dos clientes filtrado por região ou país","Filtragem Circular"),
                   ("Histograma com a distribuição de feedbacks filtrado por região ou país","Filtragem histograma"),
                   ("Gráfico de correlação Lucro vs visualizações por filme, filtrado por região ou país","Filtragem gráfico_pontos"),
                   ("Gráfico de barras com variação de lucro anual (global)","variacao lucro")]

  lbl_graficos_gerais = ttk.Label(aba_graficos, text="Gráficos com estatísticas de caráter geral:", font=("Helvetica", 9, "bold"))
  lbl_graficos_gerais.pack(anchor="w", padx=20, pady=15)
  for texto, tipo in opcoes_graficos:
    if tipo in ('Feedback Geral','Proveniência Clientes','Lucro vs Visualizações','variacao lucro','Top 5 Receitas'):  
       btn = ttk.Button(aba_graficos, text=texto, width=65, command=lambda t=tipo: executar_grafico(t))
       btn.pack(anchor="w", padx=20, pady=6)

  lbl_graficos_filtro = ttk.Label(aba_graficos, text="Gráficos com estatísticas por filtragem:", font=("Helvetica", 9, "bold"))
  lbl_graficos_filtro.pack(anchor="w", padx=20, pady=15)
  
  
  for texto, tipo in opcoes_graficos:
    if tipo not in ('Feedback Geral','Proveniência Clientes','Lucro vs Visualizações','variacao lucro','Top 5 Receitas'):  
       btn = ttk.Button(aba_graficos, text=texto, width=65, command=lambda t=tipo: executar_grafico(t))
       btn.pack(anchor="w", padx=20, pady=6)
       
# ----------------------------------------------------
# ABA 3: CONSULTAR DADOS
  aba_consultar = ttk.Frame(notebook)
  notebook.add(aba_consultar, text="🔍 Consultar")

  lbl_consultar = ttk.Label(aba_consultar, text="Selecione o tipo de consulta:", font=("Helvetica", 11, "bold"))
  lbl_consultar.pack(anchor="w", padx=20, pady=15)

  opcoes_consultas = [("Clientes", "Clientes"), ("Filmes", "Filmes"), ("Produtoras", "Produtoras"), ("Atores", "Atores"), ("Share de avaliações positivas/negativas por filme", "Share Avaliações"),
    ("Faturamento por país", "Países Faturamento"),("Rentabilidade por cliente", "Clientes por rentabilidade"),
    ("Produtora & classificação", "Classificação por produtora"),("Análise de Retenção de Clientes (Mês a Mês)","Retenção"),("Tendência de Faturação e Média Móvel (Análise Temporal)","Análise"),("Segmentação de Clientes por Padrão de Consumo (RFM Adaptado)","RFM"),("Ranking Dinâmico de Atores por Desempenho de Produtora","Ranking")]

  for texto, tipo in opcoes_consultas:
    btn = ttk.Button(aba_consultar, text=texto, width=65, command=lambda t=tipo: executar_consulta(t))
    btn.pack(anchor="w", padx=20, pady=4)
# ----------------------------------------------------
# ABA 4: ATUALIZAR DADOS
  aba_atualizar = ttk.Frame(notebook)
  notebook.add(aba_atualizar, text="⚙️ Atualizar/Remover")

  lbl_atualizar = ttk.Label(aba_atualizar, text="Selecione a ação de manutenção pretendida:", font=("Helvetica", 11, "bold"))
  lbl_atualizar.pack(anchor="w", padx=20, pady=15)

  btn_remover = ttk.Button(aba_atualizar, text="Remover acesso a contas de utilizadores inativos há mais de 90 dias", width=75, command=lambda: atualizar_dados("Remover Inativos"))
  btn_remover.pack(anchor="w", padx=20, pady=8)
  
  btn_remover_pais = ttk.Button(aba_atualizar, text="Alterar acesso a contas de utilizadores de determinado país", width=75, command=lambda: atualizar_dados("Remover inativos_pais"))
  btn_remover_pais.pack(anchor="w", padx=20, pady=8)

  btn_desconto = ttk.Button(aba_atualizar, text="Aplicar desconto de 50% aos 5 filmes que geraram mais receita", width=75,  command=lambda: atualizar_dados("Desconto 50% Top Filme"))
  btn_desconto.pack(anchor="w", padx=20, pady=8)

  btn_clientes = ttk.Button(aba_atualizar, text="Atualizar dados de cliente", width=75, command=lambda: atualizar_dados("Atualizar Cliente") )
  btn_clientes.pack(anchor="w", padx=20, pady=8)

  btn_filmes = ttk.Button(aba_atualizar, text="Atualizar dados de filmes", width=75,command=lambda: atualizar_dados("Atualizar filme"))
  btn_filmes.pack(anchor="w", padx=20, pady=8)

  btn_produtoras = ttk.Button(aba_atualizar, text="Atualizar dados de produtoras", width=75,command=lambda: atualizar_dados("Atualizar produtora"))
  btn_produtoras.pack(anchor="w", padx=20, pady=8)

  btn_remover_filme = ttk.Button(aba_atualizar, text="Remover filmes nunca vistos.", width=75, command=remover_dados)
  btn_remover_filme.pack(anchor="w", padx=20, pady=8)

# ABA 5: RELATÓRIOS
  aba_relatorios = ttk.Frame(notebook)
  notebook.add(aba_relatorios, text="📋 Relatórios")

  lbl_relatorios = ttk.Label(aba_relatorios, text="Selecione o tema do relatório:", font=("Helvetica", 11, "bold"))
  lbl_relatorios.pack(anchor="w", padx=20, pady=15)

  combo_relatorio = ttk.Combobox(aba_relatorios, values=["Informações de consumo dos clientes", "Estatísticas de filmes", "Estatísticas de produtoras"], state="readonly", width=40)
  combo_relatorio.current(0)
  combo_relatorio.pack(anchor="w", padx=20, pady=5)

  frame_botoes_relatorio = ttk.Frame(aba_relatorios)
  frame_botoes_relatorio.pack(anchor="w", padx=20, pady=20)

  btn_gerar_pdf = ttk.Button(frame_botoes_relatorio, text="Gerar relatório e Exportar para PDF", command=lambda: gerar_relatorio(combo_relatorio.get()))
  btn_gerar_pdf.grid(row=0, column=1)

  btn_sair = ttk.Button(root, text="Sair do Programa", command=fechar_app)
  btn_sair.pack(side="bottom", anchor="e", padx=15, pady=20)
  root.mainloop()