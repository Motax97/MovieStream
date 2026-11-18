import sqlite3
import ast
from tkinter import ttk, messagebox,filedialog
from menu_do_admin.operacoes.insercoes.insercoes import inserir_registos
from menu_do_admin.operacoes.insercoes.gerar_dados import inserir_feedbacks,inserir_transmissoes,gerar_registos_filme_ator

def executar_inserir(metodo, tabela):
   conn = sqlite3.connect('cinema_database.db')
   cursor = conn.cursor()
   registos_para_inserir = []
   if metodo=="Importar de um ficheiro":
     caminho_do_ficheiro = filedialog.askopenfilename( title="Selecionar Ficheiro de Dados",filetypes=[("Ficheiros de Texto", "*.txt"), ("Todos os ficheiros", "*.*")],)
     with open(caminho_do_ficheiro,"r",encoding="utf-8") as ficheiro:
     
      for linha in ficheiro:
        linha = linha.strip()
        # Ignorar linhas vazias
        if not linha:
            continue
        if linha.endswith(","):
            linha = linha[:-1]
        try:
                registo = ast.literal_eval(linha)
                registos_para_inserir.append(registo)

        except Exception as e:
            print(f"Erro ao processar a linha [{linha}]: {e}")

     if registos_para_inserir:
      if tabela=="Cliente":
            cursor.executemany("""INSERT OR IGNORE INTO cliente ( nome, email, telefone, id_pais, data_nascimento,estado) VALUES ( ?, ?, ?, ?, ?,?)"""
            ,registos_para_inserir,)
            messagebox.showinfo("Inserir Dados"," Dados inseridos com sucesso!")
      elif tabela=="Filme":
              cursor.executemany("""INSERT OR IGNORE INTO filme ( titulo, ano, duracao, id_genero, id_produtora, preco) VALUES ( ?, ?, ?, ?, ?, ?)"""
              ,registos_para_inserir,)
              messagebox.showinfo("Inserir Dados"," Dados inseridos com sucesso!")
      elif tabela=="Ator":
             cursor.executemany("""INSERT OR IGNORE INTO ator ( nome, data_nascimento, id_pais) VALUES ( ?, ?, ?)"""
             , registos_para_inserir,)
             messagebox.showinfo("Inserir Dados"," Dados inseridos com sucesso!")
      else:
             cursor.executemany("""INSERT OR IGNORE INTO produtora ( nome, id_pais, data_fundacao, telefone, email) VALUES ( ?, ?, ?, ?, ?)"""
              , registos_para_inserir,)
             messagebox.showinfo("Inserir Dados"," Dados inseridos com sucesso!")
   elif metodo=="Inserir manualmente": 
        inserir_registos(tabela)
        messagebox.showinfo("Inserir Dados"," Dados inseridos com sucesso!")
   else:
       if tabela=="Transmissao": inserir_transmissoes()
       elif tabela=="Feedback": inserir_feedbacks()
       else: gerar_registos_filme_ator()

   conn.commit()