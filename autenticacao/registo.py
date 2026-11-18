import tkinter as tk
from tkinter import ttk
import menu_do_admin.operacoes.insercoes
from menu_do_admin.operacoes.insercoes.insercoes import validar_telemovel,verificar_maioridade
import sqlite3
from menu_do_admin.operacoes.insercoes.indicativos import obter_indicativo
from tkcalendar import DateEntry
from ttkthemes import ThemedStyle
from tkinter import ttk, messagebox,filedialog
import re
from menu_do_cliente.menu_cliente import menu_cliente

pattern = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*]).{8,}$"




def abrir_janela_registo(janela_anterior):

    def validar_password(*args):
      texto_digitado = string_pw.get()
      print(f"A validar password: {texto_digitado}") # Apenas para testar no terminal
      pw = entry_passe.get()

    # 1. Pelo menos um dígito (0-9)
      if re.search(r"\d", pw):
        lbl_digito.config(fg="green", text="✔ A palavra-passe deve ter pelo menos um dígito (0-9)")
      else:
        lbl_digito.config(fg="red", text="• A palavra-passe deve ter pelo menos um dígito (0-9)")

    # 2. Uma letra maiúscula
      if re.search(r"[A-Z]", pw):
        lbl_maiuscula.config(fg="green", text="✔ Uma letra maiúscula")
      else:
        lbl_maiuscula.config(fg="red", text="• Uma letra maiúscula")

    # 3. Uma letra minúscula
      if re.search(r"[a-z]", pw):
        lbl_minuscula.config(fg="green", text="✔ Uma letra minúscula")
      else:
        lbl_minuscula.config(fg="red", text="• Uma letra minúscula")

    # 4. Um carácter especial
      if re.search(r"[!@#$%^&*(),.?\":{}|<>]", pw):
        lbl_especial.config(fg="green", text="✔ Um carácter especial")
      else:
        lbl_especial.config(fg="red", text="• Um carácter especial")

    # Sempre que mudar a password principal, verifica também a confirmação
      validar_confirmacao()

    def validar_confirmacao(*args):
      texto_confirmacao = string_conf_pw.get()
      print(f"A validar confirmação: {texto_confirmacao}")
      pw = entry_passe.get()
      conf_pw = entry_passe_conf.get()

    # Só valida se o campo de confirmação não estiver vazio
      if not conf_pw:
        lbl_match.config(text="", fg="black")
      elif pw == conf_pw:
        lbl_match.config(text="✔ As palavras-passe coincidem!", fg="green")
      else:
        lbl_match.config(text="❌ As palavras-passe não coincidem.", fg="red")
    # Cria uma nova janela independente (Toplevel)
    janela_anterior.destroy()
    conn = sqlite3.connect("cinema_database.db")
    cursor = conn.cursor()

    janela_registo = tk.Tk()
    janela_registo.title("Registo de Utilizador")
    #janela_registo.geometry("400x300")
    style = ThemedStyle(janela_registo)
    style.set_theme("breeze")
    
    # Exemplo de conteúdo dentro da nova janela
    lbl_titulo = ttk.Label(janela_registo, text="Criar Nova Conta", font=("Segoe UI", 14, "bold"))
    lbl_titulo.grid(pady=20)

    label_nome = tk.Label(janela_registo,text="Nome:", bg="#f0f0f0", font=("Arial", 10))
    label_nome.grid(row=1, column=0, padx=20, pady=(20, 5), sticky="w")

    entry_nome = ttk.Entry(janela_registo, width=30, font=("Arial", 10))
    entry_nome.grid(row=1, column=1, padx=20, pady=(20, 5), sticky="w")


    label_email = tk.Label(janela_registo,text="Email:", bg="#f0f0f0", font=("Arial", 10))
    label_email.grid(row=2, column=0, padx=20, pady=(20, 5), sticky="w")

    entry_email = ttk.Entry(janela_registo, width=30, font=("Arial", 10))
    entry_email.grid(row=2, column=1, padx=20, pady=(20, 5), sticky="w")

    string_pw = tk.StringVar()
    string_pw.trace_add("write", validar_password)
    
    string_conf_pw = tk.StringVar()
    string_conf_pw.trace_add("write", validar_confirmacao)

    label_passe= tk.Label(janela_registo,text="Palavra-passe:", bg="#f0f0f0", font=("Arial", 10))
    label_passe.grid(row=3, column=0, padx=20, pady=(20, 5), sticky="w")

    entry_passe = ttk.Entry(janela_registo, textvariable=string_pw, show="*", font=("Arial", 12), validate="key")
    entry_passe.grid(row=3, column=1, padx=20, pady=(20, 5), sticky="w")

    lbl_titulo1 = tk.Label(janela_registo, text="Digite novamente a palavra-passe:", bg="#f0f0f0",font=("Arial", 10))
    lbl_titulo1.grid(row=4, column=0, padx=20, pady=(20, 5),sticky="w")

    entry_passe_conf = ttk.Entry(janela_registo, textvariable=string_conf_pw, show="*", font=("Arial", 12),validate="key")
    entry_passe_conf.grid(row=4, column=1, padx=20,sticky="w", pady=(20, 5))

    lbl_match = tk.Label(janela_registo, text="", font=("Arial", 9, "italic"))
    lbl_match.grid(row=5,column=0, padx=20,sticky="w", pady=(20,5))

    frame_criterios = tk.Frame(janela_registo)
# Usamos grid para o frame principal, configurando o peso da coluna para expandir
    frame_criterios.grid(row=6, column=0, sticky="ew", padx=20, pady=5)
    frame_criterios.columnconfigure(0, weight=1)

    lbl_digito = tk.Label(frame_criterios, text="• A palavra-passe deve ter pelo menos um dígito (0-9)", fg="red", font=("Arial", 10))
    lbl_digito.grid(row=7, column=0, sticky="w")

    lbl_maiuscula = tk.Label(frame_criterios, text="• uma letra maiúscula", fg="red", font=("Arial", 10))
    lbl_maiuscula.grid(row=8, column=0, sticky="w")

    lbl_minuscula = tk.Label(frame_criterios, text="• uma letra minúscula", fg="red", font=("Arial", 10))
    lbl_minuscula.grid(row=9, column=0, sticky="w")

    lbl_especial = tk.Label(frame_criterios, text="• Um carácter especial", fg="red", font=("Arial", 10))
    lbl_especial.grid(row=10, column=0, sticky="w")

   # validar_passe(entry_passe)

    cursor.execute("SELECT nome FROM Pais")
    paises = [row[0] for row in cursor.fetchall()]

    tk.Label(janela_registo, text="Selecione o país:",bg="#f0f0f0", font=("Arial", 10)).grid(row=11, column=0, padx=20, pady=(20,5), sticky="w")
    combo_pais = ttk.Combobox(janela_registo, values=list(paises))
    combo_pais.grid(row=11, column=1, columnspan=2, padx=20, pady=(20,5), sticky="ew")
    if paises: combo_pais.current(0) 


    def mudar_pais(event):
      combo_selecionado = event.widget 
      pais = combo_selecionado.get()
      cursor.execute("SELECT id_pais FROM Pais WHERE nome = ?",(pais,))
      res = cursor.fetchone()
      id_pais = res[0] if res else None

# Associa o evento de alteração da combobox à função acima
    combo_pais.bind("<<ComboboxSelected>>", mudar_pais)
    #id_pais= res[0]
    
    def atualizar_indicativo(event):
      pais_selecionado = combo_pais.get()
      indicativo = obter_indicativo(pais_selecionado)
      entry_telemovel.delete(0, tk.END)
      entry_telemovel.insert(0, f"{indicativo} ")
      entry_telemovel.focus()

    combo_pais.bind("<<ComboboxSelected>>", atualizar_indicativo)
   
    tk.Label(janela_registo, text="Insira o número de telemóvel:",bg="#f0f0f0", font=("Arial", 10)).grid(row=12, column=0, padx=20, pady=(20,5), sticky="w")

    v_cmd = janela_registo.register(validar_telemovel)
    entry_telemovel = ttk.Entry(janela_registo,style="TEntry",width=30, validate="key", validatecommand=(v_cmd, '%P'))
    entry_telemovel.grid(row=12, column=1, padx=20, pady=(20,5),sticky="w")

    lbl_data = tk.Label(janela_registo, text="Insira a data:", bg="#FBFBFB", font=("Arial", 10))
    lbl_data.grid(row=13, column=0, padx=20, pady=(20, 5), sticky="w")

    entry_data = DateEntry (janela_registo,  font=("Segoe UI", 10),background="#0078d4", foreground="white", headersbackground="#f5f5f7",  headersforeground="#333333", selectbackground="#0078d4", selectforeground="white", bordercolor="#ccc", normalbackground="white", normalforeground="#333333",  weekendbackground="#f9f9f9",  weekendforeground="#333333", date_pattern="yyyy-mm-dd")
    entry_data.grid(row=13, column=1, padx=20, pady=(20, 5), sticky="w") 

    btn_registar = ttk.Button(janela_registo, text="Registar",command=lambda:registar_cliente(entry_nome.get(),entry_email.get(),entry_passe.get(),entry_telemovel.get(),entry_data.get()))
    btn_registar.grid(row=14, column=0, columnspan=2, padx=20, pady=30, sticky="ew")

    def registar_cliente(nome,email,passe,telemovel,data_nascimento):
    
      if not validar_passe(passe):
        messagebox.showwarning("Aviso","A palavra-passe precisa de ter pelo menos um dígito, uma maiúscula, uma minúscula e um caracter especial.")
        return
      if not verificar_maioridade(data_nascimento):
        messagebox.showwarning("Aviso","Tem de ter pelo menos 18 anos para se registar!")
        return
      pais = combo_pais.get()
      cursor.execute("SELECT id_pais FROM Pais WHERE nome = ?", (pais,))
      res = cursor.fetchone()
      id_pais = res[0] if res else None

      cursor.execute("""INSERT INTO Cliente (nome, email, passeword,telefone, data_nascimento,id_pais, estado) VALUES (?, ?, ?, ?, ?, ?, ?)""",(nome, email, passe, telemovel,data_nascimento, id_pais, "Inativo"))
      conn.commit()
      messagebox.showinfo("Sucesso","Registado efetuado com sucesso!")
      conn.close()
      janela_registo.destroy()
      menu_cliente(nome)


def validar_passe(password):
    if re.match(pattern, password):
        return True
    return messagebox.showwarning("Aviso","A palavra-passe tem de ter pelo menos um caracter maiúsculo, uma minúscula, um dígito e um caracter especial")
    