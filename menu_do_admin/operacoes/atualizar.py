import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from ttkthemes import ThemedStyle
from PIL import Image, ImageTk

def atualizar_dados(opcao):
    # Utilizar o bloco 'with' garante que a ligação fecha automaticamente
    try:
        with sqlite3.connect('cinema_database.db',timeout=10.0) as conn:
            cursor = conn.cursor()
            
            if opcao == "Remover Inativos":
                query = """
                UPDATE Cliente SET estado = 'Inativo' 
                WHERE id_cliente IN (
                    SELECT id_cliente FROM Transmissao
                    GROUP BY id_cliente 
                    HAVING ABS(JULIANDAY(DATE('now')) - JULIANDAY(MAX(data_transmissao))) > 90
                );
                """
                cursor.execute(query)
                conn.commit()
                messagebox.showinfo("Atualizar Dados", "Utilizadores desativados com sucesso!")
                
            elif opcao == "Desconto 50% Top Filme":
                query = """
                UPDATE Filme SET preco = ROUND(preco - preco * 0.5, 2)
                WHERE id_filme = (
                    SELECT f.id_filme FROM filme f 
                    INNER JOIN Transmissao t ON f.id_filme = t.id_filme 
                    GROUP BY f.id_filme
                    ORDER BY SUM(t.preco_compra) DESC LIMIT 1
                );
                """
                cursor.execute(query)
                conn.commit()
                messagebox.showinfo("Atualizar Dados", "Desconto aplicado com sucesso!")
            elif opcao == "Remover inativos_pais":

                root = tk.Toplevel()
                root.title("Inativar utilizadores")
                root.geometry("400x300")
                root.configure(bg="#f0f0f0")
                logo_original = Image.open("cinema-movie-camera.webp")
                logo_resize = logo_original.resize((120, 120), Image.Resampling.LANCZOS)
                img_logo = ImageTk.PhotoImage(logo_resize)
                icon_resize = logo_original.resize((32, 32), Image.Resampling.LANCZOS)
                img_icon = ImageTk.PhotoImage(icon_resize)
                root.iconphoto(False, img_icon)

                cursor.execute("SELECT id_pais,nome FROM Pais")
                pais = [f"{row[0]} - {row[1]}" for row in cursor.fetchall()]

                tk.Label(root, text="Selecione o estado:", bg="#f0f0f0", font=("Arial", 10)).grid(row=0, column=0, padx=20, pady=10, sticky="w")
                combo_estado = ttk.Combobox(root, values=['Ativo','Inativo'], state="readonly")
                combo_estado.grid(row=0, column=1, padx=20, pady=10, sticky="ew")

                tk.Label(root, text="Selecione o país:", bg="#f0f0f0", font=("Arial", 10)).grid(row=1, column=0, padx=20, pady=10, sticky="w")
                combo_pais = ttk.Combobox(root, values=pais, state="readonly")
                combo_pais.grid(row=1, column=1, padx=20, pady=10, sticky="ew")

                def alterar_acesso():
                
                  pais_sel = str(combo_pais.get()).split('-')[0]
                  estado_sel = combo_estado.get()
                  query = """ UPDATE Cliente SET estado = ? WHERE id_pais = ? """
                  cursor.execute(query,(estado_sel,pais_sel,))
                  conn.commit()
                  messagebox.showinfo("Atualizar Dados", f"Utilizadores {'desativados' if estado_sel=='Inativado' else 'ativados' } com sucesso!")

                btn_atualizar = ttk.Button(root, text="Atualizar Dados", width=20, command=alterar_acesso)
                btn_atualizar.grid(row=4, column=0, padx=20, pady=10, sticky="w")
                root.mainloop()

            else:
              root = tk.Toplevel()
              root.title("Movie Stream - Sistema de Gestão de Cinema")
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
              style.configure("Botao.TButton",background="#2ecc71",foreground="#2ecc71",font=("Segoe UI", 10, "bold"),padding=10)

              nome = tk.Label(root, text=f"Selecione {'o cliente' if opcao=="Atualizar Cliente" else 'o filme' if opcao=="Atualizar filme" else 'a produtora'}:", bg="#f0f0f0",font=("Arial", 10))
              nome.grid(row=0, column=0, padx=20, pady=(15, 5), sticky="w")
    
              if opcao == "Atualizar Cliente":
                cursor.execute("SELECT id_cliente,nome FROM Cliente ORDER BY id_cliente")
              elif opcao == "Atualizar produtora":
                cursor.execute("SELECT id_produtora,nome FROM Produtora ORDER BY id_produtora")
              else:
                cursor.execute("SELECT id_filme,titulo FROM Filme ORDER BY id_filme")

              dados = [f"{row[0]} - {row[1]}" for row in cursor.fetchall()]

              entry_nome = ttk.Combobox(root, values=dados, state="readonly", width=28)
              entry_nome.grid(row=0, column=1, padx=20, pady=(15, 5), sticky="w")

              if opcao != "Atualizar filme":

                label_telefone = tk.Label(root, text="Insira o número de telemóvel:", bg="#f0f0f0", font=("Arial", 10))
                label_telefone.grid(row=1, column=0, padx=20, pady=(20, 5), sticky="w")
                
                entry_telefone = ttk.Entry(root, width=30, font=("Arial", 10))
                entry_telefone.grid(row=1, column=1, padx=20, pady=(20, 5), sticky="w")

                label_email = tk.Label(root, text="Insira o email:", bg="#f0f0f0", font=("Arial", 10))
                label_email.grid(row=2, column=0, padx=20, pady=(20, 5), sticky="w")
                
                entry_email = ttk.Entry(root, width=30, font=("Arial", 10))
                entry_email.grid(row=2, column=1, padx=20, pady=(20, 5), sticky="w")

              else:
                label_preco = tk.Label(root, text="Insira o preco:", bg="#f0f0f0", font=("Arial", 10))
                label_preco.grid(row=1, column=0, padx=20, pady=(20, 5), sticky="w")
                
                spin_preco = ttk.Spinbox(root, from_=0.00, to=500.00, increment=0.01, width=28, font=("Arial", 10))
                spin_preco.set(0.00) 
                spin_preco.grid(row=1, column=1, padx=20, pady=(20, 5), sticky="w")
                
              def executar_update():
                    id = entry_nome.get().split('-')[0]
                    if opcao!='Atualizar filme':
                      novo_telefone = entry_telefone.get()
                      novo_email = entry_email.get() if not None else email
                    else:
                      novo_preco = spin_preco.get()
                    
                    try:
                        with sqlite3.connect('cinema_database.db') as conn_sub:
                            curr_sub = conn_sub.cursor()
                            if opcao!='Atualizar filme':
                                if opcao=="Atualizar Cliente":
                                  consulta = "UPDATE Cliente SET telefone = ?,email=? WHERE id_cliente = ?"
                                else:
                                  consulta = "UPDATE Produtora SET telefone = ?,email=? WHERE id_produtora = ?"
                                curr_sub.execute(consulta, (novo_telefone, novo_email,id))
                            else:
                                 consulta = "UPDATE Filme SET preco = ? WHERE id_filme = ?"
                                 curr_sub.execute(consulta, (novo_preco, id))
                            conn_sub.commit()
                            messagebox.showinfo("Sucesso", f"{'Cliente' if opcao=="Atualizar Cliente" else 'Filme' if opcao=="Atualizar filme" else 'Produtora'} atualizado com sucesso!")
                            root.destroy()
                    except sqlite3.Error as e:
                        messagebox.showerror("Erro", f"Erro na Base de Dados: {e}")
                
              btn_atualizar = ttk.Button(root, text="Atualizar Dados", width=20, command=executar_update)
              btn_atualizar.grid(row=4, column=0, padx=20, pady=10, sticky="w")
              root.mainloop()

    except sqlite3.Error as err:
        messagebox.showerror("Erro de Base de Dados", f"Ocorreu um erro: {err}")

def remover_dados():
  try:
      with sqlite3.connect('cinema_database.db',timeout=10.0) as conn:
        cursor = conn.cursor()
        query=""" DELETE FROM Filme WHERE id_filme NOT IN (SELECT id_filme FROM Transmissao) """
        cursor.execute(query)
        conn.commit()
        messagebox.showinfo("Remover filmes", "Filmes removidos com sucesso!")
  
  except sqlite3.Error as err:
        messagebox.showerror("Erro de Base de Dados", f"Ocorreu um erro: {err}")

