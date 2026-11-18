import sqlite3
from tkinter import ttk, messagebox,filedialog
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph,Spacer
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.graphics.shapes import Drawing, Rect, String

def criar_logo_cinema():
    d = Drawing(60, 50)
    # Corpo principal da claquete
    d.add(Rect(0, 0, 50, 40, fillColor=colors.HexColor("#1A1A1A"), strokeColor=None))
    # Topo articulado da claquete
    d.add(Rect(0, 32, 50, 8, fillColor=colors.HexColor("#333333"), strokeColor=None))
    # Detalhes brancos alternados da claquete
    for i in range(0, 50, 10):
        d.add(Rect(i, 34, 5, 5, fillColor=colors.white, strokeColor=None))
    # Texto interno do logo
    d.add(String(12, 15, "FILMES", fontSize=8, fillColor=colors.white, fontName="Helvetica-Bold"))
    return d

def gerar_relatorio(opcao):
    conn = sqlite3.connect('cinema_database.db')
    cursor = conn.cursor()
    if opcao=="Informações de consumo dos clientes":
                 cursor.execute("""SELECT 
    c.nome AS 'nome',
    p.nome AS pais,r.nome AS regiao,
    CAST(ROUND(t.duracao_media_visualizacao, 0) AS INT) || ' min' AS media,
    ROUND((agg_taxa_conclusao * 100), 1) || ' %' AS taxa_conclusao,
    CASE 
        WHEN (CAST(strftime('%Y', 'now') AS INTEGER) - CAST(strftime('%Y', c.data_nascimento) AS INTEGER)) BETWEEN 18 AND 29 THEN 'Jovem'
        WHEN (CAST(strftime('%Y', 'now') AS INTEGER) - CAST(strftime('%Y', c.data_nascimento) AS INTEGER)) BETWEEN 30 AND 49 THEN 'Adulto'
        WHEN (CAST(strftime('%Y', 'now') AS INTEGER) - CAST(strftime('%Y', c.data_nascimento) AS INTEGER)) BETWEEN 50 AND 65 THEN 'Sénior'
        ELSE 'Idoso' 
    END AS faixa_etaria,
    t.total_gasto || ' €' AS total,
    IFNULL(ROUND(f.feedback_medio_cliente, 2), 0) AS feedback_medio,
    CASE 
        WHEN t.total_gasto > (SELECT ROUND(AVG(total_sub), 2) FROM (SELECT SUM(preco_compra) AS total_sub FROM Transmissao GROUP BY id_cliente) AS su) THEN 'Sim'
        ELSE 'Não'
    END AS gasta_acima_media,
    CASE 
        WHEN f.feedback_medio_cliente IS NULL OR f.feedback_medio_cliente = 0 THEN 'Nenhum'
        ELSE f_classif.favorito
    END AS favorito,
    IFNULL(f_mais_visto.filme_mais_visto, 'Nenhum') AS filme_mais_visto
FROM Cliente c
INNER JOIN (
    SELECT 
        t.id_cliente, 
        SUM(t.preco_compra) AS total_gasto, 
        AVG(t.duracao) AS duracao_media_visualizacao,
        SUM(CAST(CASE WHEN t.duracao >= f.duracao THEN 1 ELSE 0 END AS FLOAT)) / COUNT(*) AS agg_taxa_conclusao
    FROM Transmissao t
    JOIN Filme f ON t.id_filme = f.id_filme
    GROUP BY t.id_cliente
) t ON c.id_cliente = t.id_cliente
JOIN Pais p ON c.id_pais = p.id_pais
JOIN Regiao r ON p.id_regiao = r.id_regiao
LEFT JOIN (
    SELECT id_cliente,
           IFNULL(AVG(CAST(classificacao AS FLOAT)), 0) AS feedback_medio_cliente
    FROM Feedback 
    GROUP BY id_cliente
) f ON c.id_cliente = f.id_cliente
-- 1. CORREÇÃO: Filme Favorito (Melhor Classificado) com desempate
LEFT JOIN (
    SELECT id_cliente,
           CASE 
               WHEN COUNT(CASE WHEN rnk = 1 THEN 1 END) > 1 THEN 'Nenhum'
               ELSE MAX(CASE WHEN rnk = 1 THEN titulo END)
           END AS favorito
    FROM (
        SELECT fb.id_cliente, fi.titulo,
               DENSE_RANK() OVER (PARTITION BY fb.id_cliente ORDER BY fb.classificacao DESC) as rnk
        FROM Feedback fb
        JOIN Filme fi ON fb.id_filme = fi.id_filme
    ) 
    GROUP BY id_cliente
) f_classif ON c.id_cliente = f_classif.id_cliente
-- 2. CORREÇÃO: Filme Mais Visto com desempate
LEFT JOIN (
    SELECT id_cliente,
           CASE 
               WHEN COUNT(CASE WHEN rnk = 1 THEN 1 END) > 1 THEN 'Nenhum'
               ELSE MAX(CASE WHEN rnk = 1 THEN titulo END)
           END AS filme_mais_visto
    FROM (
        SELECT t.id_cliente, fi.titulo,
               DENSE_RANK() OVER (PARTITION BY t.id_cliente ORDER BY COUNT(t.id_filme) DESC) as rnk
        FROM Transmissao t
        JOIN Filme fi ON t.id_filme = fi.id_filme
        GROUP BY t.id_cliente, fi.id_filme, fi.titulo
    )
    GROUP BY id_cliente
) f_mais_visto ON c.id_cliente = f_mais_visto.id_cliente
GROUP BY c.id_cliente;""")
    elif opcao=="Estatísticas de filmes":
                cursor.execute("""SELECT f.titulo AS Filme, g.descricao AS Genero, prod.nome AS Produtora, (SELECT CAST(IFNULL(ROUND(AVG(CAST(t.duracao AS INT)), 0), 0) AS INT)  || ' min' 
                              FROM Transmissao t WHERE t.id_filme = f.id_filme) AS Duracao_média,
                             (SELECT IFNULL(SUM(t.preco_compra), 0) || ' €' FROM Transmissao t WHERE t.id_filme = f.id_filme) AS Receita,
                             (SELECT IFNULL(ROUND(AVG(CAST(fb.classificacao AS FLOAT)), 1), 0.0) 
 FROM Feedback fb 
 WHERE fb.id_filme = f.id_filme) AS Feedback_Medio,

                            (SELECT 
    CASE 
        WHEN idade_med BETWEEN 18 AND 29 THEN idade_med || ' anos - Jovem'
        WHEN idade_med BETWEEN 30 AND 49 THEN idade_med || ' anos - Adulto'
        WHEN idade_med BETWEEN 50 AND 64 THEN idade_med || ' anos - Sénior'
        ELSE idade_med || ' anos - Idoso (65+)'
    END
 FROM (
    SELECT CAST(AVG(CAST((STRFTIME('%Y%m%d', 'now') - STRFTIME('%Y%m%d', c.data_nascimento)) / 10000 AS INT)) AS INT) AS idade_med
    FROM Transmissao t 
    JOIN Cliente c ON t.id_cliente = c.id_cliente 
    WHERE t.id_filme = f.id_filme
 )) AS Idade_media,
                             (SELECT r.nome FROM Transmissao t JOIN Cliente c ON t.id_cliente = c.id_cliente JOIN Pais p ON c.id_pais = p.id_pais
                             JOIN Regiao r ON p.id_regiao = r.id_regiao WHERE t.id_filme = f.id_filme GROUP BY r.nome ORDER BY COUNT(*) DESC
                             LIMIT 1) AS Regiao_Publico FROM Filme f JOIN Genero g ON f.id_genero = g.id_genero JOIN Produtora prod ON f.id_produtora = prod.id_produtora;""")
    else:
                cursor.execute("""SELECT 
    p.nome AS Produtora,
    
    -- Percentagem de Atores Nacionais (0% se não houver)
    -- Percentagem de Atores Nacionais (0.0% se não houver)
CONCAT(
    COALESCE(
        ROUND(
            (100.0 * COUNT(DISTINCT CASE WHEN a.id_pais = p.id_pais THEN a.id_ator END)) 
            / 
            NULLIF(COUNT(DISTINCT a.id_ator), 0), 
            1
        ), 
        0.0
    ), 
    '%'
) AS At_Nacionais,

    
    -- Percentagem de Atores Estrangeiros (0% se não houver)
   -- Percentagem de Atores Estrangeiros (0.0% se não houver)
CONCAT(
    COALESCE(
        ROUND(
            (100.0 * COUNT(DISTINCT CASE WHEN a.id_pais <> p.id_pais THEN a.id_ator END)) 
            / 
            NULLIF(COUNT(DISTINCT a.id_ator), 0), 
            1
        ), 
        0.0
    ), 
    '%'
) AS At_Estrangeiros,

    
    -- Receita Total (0 ou 0€ se não houver transmissões)
    COALESCE(
        (SELECT CONCAT(ROUND(COALESCE(SUM(t2.preco_compra), 0), 2), '€') 
         FROM Filme f2 
         JOIN Transmissao t2 ON f2.id_filme = t2.id_filme 
         WHERE f2.id_produtora = p.id_produtora), 
        '0€'
    ) AS Receita,
    
    -- Reputação Média
    COALESCE((SELECT ROUND(AVG(CAST(fb2.classificacao AS REAL)), 2) 
     FROM Filme f2 
     JOIN Feedback fb2 ON f2.id_filme = fb2.id_filme 
     WHERE f2.id_produtora = p.id_produtora),0) AS Reputacao,
     
    -- Filme com Maior Lucro ('Nenhum' se não houver)
    COALESCE(
        (SELECT f2.titulo 
         FROM Filme f2 
         JOIN Transmissao t2 ON f2.id_filme = t2.id_filme 
         WHERE f2.id_produtora = p.id_produtora 
         GROUP BY f2.id_filme, f2.titulo 
         ORDER BY SUM(t2.preco_compra) DESC 
         LIMIT 1), 
        'Nenhum'
    ) AS Filme_Lucrativo,
    
    -- Género Favorito ('Nenhum' se não houver avaliações)
    COALESCE(
    (SELECT CASE WHEN COUNT(*) OVER() > 1 THEN 'Nenhum' ELSE max_genero.descricao END
     FROM (
         SELECT g2.descricao,
                RANK() OVER (ORDER BY AVG(CAST(fb2.classificacao AS REAL)) DESC) AS rnk
         FROM Filme f2
         JOIN Feedback fb2 ON f2.id_filme = fb2.id_filme
         JOIN Genero g2 ON f2.id_genero = g2.id_genero
         WHERE f2.id_produtora = p.id_produtora
         GROUP BY g2.id_genero, g2.descricao
     ) max_genero
     WHERE max_genero.rnk = 1
     LIMIT 1),
    'Nenhum'
) AS Genero_Fav,
    
    COALESCE(
    (SELECT CASE WHEN COUNT(*) OVER() > 1 THEN 'Nenhum' ELSE fx.faixa END
     FROM (
         SELECT 
             CASE 
                 WHEN (strftime('%Y', 'now') - strftime('%Y', c2.data_nascimento)) BETWEEN 18 AND 29 THEN '18-29 Jovem'
                 WHEN (strftime('%Y', 'now') - strftime('%Y', c2.data_nascimento)) BETWEEN 30 AND 49 THEN '30-49 Adulto'
                 ELSE '50+ Sénior'
             END AS faixa,
             RANK() OVER (ORDER BY COUNT(*) DESC) AS rnk
         FROM Transmissao t2
         JOIN Cliente c2 ON t2.id_cliente = c2.id_cliente
         JOIN Filme f2 ON t2.id_filme = f2.id_filme
         WHERE f2.id_produtora = p.id_produtora
         GROUP BY faixa
     ) fx
     WHERE fx.rnk = 1
     LIMIT 1),
    'Nenhum'
) AS Faixa_Etaria,
   COALESCE(
    (SELECT CASE WHEN COUNT(*) OVER() > 1 THEN 'Nenhum' ELSE reg.nome END
     FROM (
         SELECT r2.nome,
                RANK() OVER (ORDER BY COUNT(*) DESC) AS rnk
         FROM Transmissao t2
         JOIN Cliente c2 ON t2.id_cliente = c2.id_cliente
         JOIN Pais pa2 ON c2.id_pais = pa2.id_pais
         JOIN Regiao r2 ON pa2.id_regiao = r2.id_regiao
         JOIN Filme f2 ON t2.id_filme = f2.id_filme
         WHERE f2.id_produtora = p.id_produtora
         GROUP BY r2.id_regiao, r2.nome
     ) reg
     WHERE reg.rnk = 1
     LIMIT 1),
    'Nenhum'
) AS Regiao_Publico


FROM Produtora p 
LEFT JOIN Filme f ON p.id_produtora = f.id_produtora
LEFT JOIN Filme_Ator fa ON f.id_filme = fa.id_filme 
LEFT JOIN Ator a ON fa.id_ator = a.id_ator 
LEFT JOIN Transmissao t ON f.id_filme = t.id_filme
LEFT JOIN Feedback fb ON f.id_filme = fb.id_filme 
GROUP BY p.id_produtora, p.nome, p.id_pais;
""")

    headers = [description[0] for description in cursor.description]
    dados = cursor.fetchall()
    #nome_arquivo="dados_estatisticos_clientes.pdf" if opcao=="Informações de consumo dos clientes" else "dados_estatisticos_filmes.pdf" if opcao=="Estatísticas de filmes" else "dados_estatisticos_produtoras.pdf"
    caminho_arquivo = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("Arquivos PDF", "*.pdf"), ("Todos os arquivos", "*.*")], title="Salvar PDF como...")
    doc = SimpleDocTemplate(caminho_arquivo,pagesize=letter,rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40 )
    styles = getSampleStyleSheet()
    # Definição dos estilos de texto customizados
    estilo_titulo = ParagraphStyle('TituloHeader',parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=22, leading=26, textColor=colors.HexColor("#1A1A1A")) 
    estilo_cabecalho_tabela = ParagraphStyle('TextoCabecalhoTabela', fontName='Helvetica-Bold',fontSize=10, leading=12, textColor=colors.white, alignment=1 )
    estilo_celula_tabela = ParagraphStyle('TextoCelulaTabela', fontName='Helvetica',fontSize=9, leading=12, textColor=colors.HexColor("#333333"),alignment=1 )

    elementos_pdf = []
    # 1. CONSTRUÇÃO DO CABEÇALHO (Logo + Título)
    logo = criar_logo_cinema()
    titulo="Dados estatísticos dos clientes" if opcao=="Informações de consumo dos clientes" else "Dados estatísticos dos filmes" if opcao=="Estatísticas de filmes" else "Dados estatísticos das produtoras"
    titulo_texto = Paragraph(titulo, estilo_titulo) 
    # Alinha o logótipo e o título lado a lado usando uma tabela invisível
    tabela_header = Table([[logo, titulo_texto]], colWidths=[60, 470])
    tabela_header.setStyle(TableStyle([ ('VALIGN', (0,0), (-1,-1), 'MIDDLE'), ('ALIGN', (0,0), (0,0), 'LEFT'), ('LEFTPADDING', (1,0), (1,0), 10), ('BOTTOMPADDING', (0,0), (-1,-1), 15), ]))
    elementos_pdf.append(tabela_header)
    elementos_pdf.append(Spacer(1, 10))
    # Inicializa a estrutura da tabela com os títulos das colunas
    if opcao=="Informações de consumo dos clientes":
        nomes=["Nome","País","Região","Duração Média","Taxa Conclusão","Faixa Etária","Gasto total","Nota média","Gasto > média?","Favorito","Mais visto"]
    elif opcao=="Estatísticas de filmes":
        nomes=["Filme","Género","Produtora","Duração média","Receita","Feedback Médio","Idade média","Região Público"]  
    else:
        nomes=["Produtora","Nacionais","Estrangeiros","Receita total","Reputação","Filmes + lucrativo","Gênero favorito","Faixa etária","Região Público"]

    dados_finais_tabela = [[ Paragraph(legenda, estilo_cabecalho_tabela) for legenda in nomes]]
    for linha in dados:
         dados_finais_tabela.append([Paragraph(str(linha[i]),estilo_celula_tabela)  for i in range(len(linha))])
         
    tabela_dados = Table(dados_finais_tabela)
    estilo_tabela = [('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1A1A1A")), ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                     ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),('TOPPADDING', (0, 0), (-1, -1), 8), ('BOTTOMPADDING', (0, 0), (-1, -1), 8), ]   
    # Aplica efeito alternado de cores nas linhas (Zebra)
    for i in range(1, len(dados_finais_tabela)):
        if i % 2 == 0:
            estilo_tabela.append(('BACKGROUND', (0, i), (-1, i), colors.HexColor("#F9F9F9")))
        else:
            estilo_tabela.append(('BACKGROUND', (0, i), (-1, i), colors.white))         
    # Adiciona uma borda leve na parte inferior de cada linha
    estilo_tabela.append(('LINEBELOW', (0, 1), (-1, -1), 0.5, colors.HexColor("#E0E0E0")))
    tabela_dados.setStyle(TableStyle(estilo_tabela))
    elementos_pdf.append(tabela_dados)
    # Grava e gera o arquivo PDF final
    doc.build(elementos_pdf)
    messagebox.showinfo("PDG Gerado","PDF criado com sucesso!")