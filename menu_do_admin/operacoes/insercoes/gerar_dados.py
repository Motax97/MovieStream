import sqlite3
import random
from datetime import datetime, timedelta
from tkinter import ttk, messagebox,filedialog

def inserir_transmissoes():
    conn = sqlite3.connect('cinema_database.db')
    cursor = conn.cursor()

    cursor.execute("SELECT id_filme, duracao, preco FROM Filme")
    filmes = cursor.fetchall()
    
    cursor.execute("SELECT id_cliente FROM Cliente WHERE estado='Ativo'")
    clientes = [row[0] for row in cursor.fetchall()]
  
    if not filmes or not clientes:
        print("Erro: Certifica-te de que as tabelas Filme e Cliente têm dados.")
        conn.close()
        return

    novas_transmissoes = []
    
    for _ in range(300):
        cliente_id = random.choice(clientes)
        filme_id, duracao_filme, preco_filme = random.choice(filmes)
        
        duracao_transmissao = random.randint(1, duracao_filme)
        preco_compra = preco_filme
        
        data_aleatoria = datetime.now() - timedelta(days=random.randint(0, 365))
        data_transmissao = data_aleatoria.strftime('%Y-%m-%d')
        
        novas_transmissoes.append(( filme_id, cliente_id, data_transmissao,  duracao_transmissao, preco_compra ))

    comando_insert = """INSERT INTO Transmissao (id_filme, id_cliente, data_transmissao, duracao,preco_compra) VALUES (?, ?, ?, ?,?) """
    try:
        cursor.executemany(comando_insert, novas_transmissoes)
        conn.commit()
        print("Dados inseridos com sucesso!")
        messagebox.showinfo("Sucesso","Dados inseridos com sucesso!")
    except sqlite3.Error as e:
        print(f"Erro ao inserir registos: {e}")

def inserir_feedbacks():
    conn = sqlite3.connect('cinema_database.db')
    cursor = conn.cursor()
    try:
        cursor.execute(""" SELECT DISTINCT t.id_cliente, t.id_filme FROM transmissao t WHERE NOT EXISTS ( SELECT 1  FROM Feedback f 
                      WHERE f.id_cliente = t.id_cliente AND f.id_filme = t.id_filme )""")
        pares_elegiveis = cursor.fetchall()
        
        if not pares_elegiveis:
            print("Não existem novos registos elegíveis para inserção de feedback.")
            messagebox.showwarning("Aviso","Não existem novos registos elegíveis para inserção de feedback.")
            return
        # Ajustar a quantidade de inserções caso peçam mais do que o disponível
        quantidade = min(100, len(pares_elegiveis))
        # 3. Selecionar aleatoriamente N combinações de (cliente, filme) sem repetição
        selecionados = random.sample(pares_elegiveis, quantidade) 
        # 4. Inserir os novos feedbacks na tabela
        for id_cliente, id_filme in selecionados:
            classificacao = round(random.uniform(1.0, 5.0), 1)
            
            cursor.execute("SELECT IFNULL(MAX(id_feedback), 0) + 1 FROM Feedback")
            proximo_id = cursor.fetchone()[0]
            
            cursor.execute("""
                INSERT INTO Feedback (id_feedback, id_filme, id_cliente, classificacao)
                VALUES (?, ?, ?, ?)
            """, (proximo_id, id_filme, id_cliente, classificacao))
            
            print(f"Feedback inserido: Cliente {id_cliente} -> Filme {id_filme} | Nota: {classificacao}")
        
        conn.commit()
        print(f"\nSucesso: {quantidade} novos feedbacks inseridos!")
        messagebox.showinfo("Sucesso",f"{quantidade} novos feedbacks inseridos!")
        
    except sqlite3.Error as e:
        print(f"Erro na base de dados: {e}")
        conn.rollback()


def gerar_registos_filme_ator():
    conn = sqlite3.connect('cinema_database.db')
    cursor = conn.cursor()
    try:
        # 1. Procurar todos os atores e filmes
        cursor.execute("SELECT id_ator FROM Ator")
        atores = [row[0] for row in cursor.fetchall()]

        cursor.execute("SELECT id_produtora, id_filme FROM Filme")
        dados_filmes = cursor.fetchall()
        
        if not atores or not dados_filmes:
            print("Erro: Certifique-se de que existem atores e filmes registados na base de dados.")
            return

        # Mapear quais filmes pertencem a cada produtora
        filmes_por_produtora = {}
        for id_produtora, id_filme in dados_filmes:
            if id_produtora not in filmes_por_produtora:
                filmes_por_produtora[id_produtora] = []
            filmes_por_produtora[id_produtora].append(id_filme)

        # Mapear a qual produtora cada filme pertence (para consulta rápida)
        produtora_do_filme = {id_filme: id_produtora for id_produtora, id_filme in dados_filmes}

        # 2. Procurar registos já existentes para não duplicar e respeitar o vínculo com a produtora
        # NOTA: Ajuste o nome da tabela 'Filme_Ator' e das colunas conforme o seu esquema real
        try:
            cursor.execute("SELECT id_filme, id_ator FROM Filme_Ator")
            registos_existentes = set(cursor.fetchall())
        except sqlite3.OperationalError:
            # Caso a tabela esteja vazia ou use nomes diferentes
            registos_existentes = set()

        # Descobrir a qual produtora cada ator já está vinculado (com base no histórico)
        produtora_do_ator = {}
        for id_filme, id_ator in registos_existentes:
            if id_filme in produtora_do_filme:
                produtora_do_ator[id_ator] = produtora_do_filme[id_filme]

        produtoras_disponiveis = list(filmes_por_produtora.keys())
        registos_a_inserir = []

        # 3. Processar cada ator para esgotar as possibilidades válidas
        for id_ator in atores:
            # Se o ator já tem histórico, mantém a mesma produtora. Se não, escolhe uma nova.
            if id_ator in produtora_do_ator:
                produtora_escolhida = produtora_do_ator[id_ator]
            else:
                produtora_escolhida = random.choice(produtoras_disponiveis)
                produtora_do_ator[id_ator] = produtora_escolhida  # Guarda o vínculo para execuções futuras

            # Filmes possíveis para este ator (apenas da produtora dele)
            filmes_da_produtora = filmes_por_produtora[produtora_escolhida]

            # Encontrar quais destes filmes o ator AINDA NÃO participou
            filmes_restantes = [
                id_filme for id_filme in filmes_da_produtora 
                if (id_filme, id_ator) not in registos_existentes
            ]

            # Se ainda houverem filmes disponíveis, adiciona todos até esgotar as possibilidades
            for id_filme in filmes_restantes:
                registos_a_inserir.append((id_filme, id_ator))

        # 4. Inserir os novos dados sem apagar os antigos
        if registos_a_inserir:
            # Substitua 'Filme_Ator' pelo nome correto da sua tabela de associação
            cursor.executemany("INSERT INTO Filme_Ator (id_filme, id_ator) VALUES (?, ?)", registos_a_inserir)
            conn.commit()
            print(f"Sucesso: Foram adicionados {len(registos_a_inserir)} novos registos sem apagar os anteriores.")
            messagebox.showinfo("Sucesso"," Dados inseridos com sucesso!")
        else:
            print("Todas as possibilidades de participação já foram esgotadas!")
            messagebox.showerror("Erro","Todas as combinações de participação esgotadas!")

    except sqlite3.Error as e:
        print(f"Erro na base de dados: {e}")
        conn.rollback()
    finally:
        conn.close()
