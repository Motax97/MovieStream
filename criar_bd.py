import sqlite3
import os

def inserir_generos():
  conn = sqlite3.connect('cinema_database.db')
  cursor = conn.cursor()

  generos=['Ação','Comédia','Drama','Ficção Científica','Romance','Terror','Suspense','Animação','Documentário','Aventura']

  for i in range(0,len(generos)):
      cursor.execute("INSERT INTO Genero (id_genero, descricao) VALUES (?,?);""",(i+1,generos[i]))
  conn.commit()

def inserir_regioes():
  conn = sqlite3.connect('cinema_database.db')
  cursor = conn.cursor()

  cursor.execute("INSERT INTO Regiao(id_regiao,nome) VALUES (1,'América'),(2,'Europa'),(3,'Ásia'),(4,'África'),(5,'Oceania')")
  conn.commit()

def inserir_paises():
   conn = sqlite3.connect('cinema_database.db')
   cursor = conn.cursor()

   dados=[(1, 1, 'Antígua e Barbuda'),(2, 1, 'Argentina'),(3, 1, 'Bahamas'),(4, 1, 'Barbados'),(5, 1, 'Belize'),(6, 1, 'Bolívia'),(7, 1, 'Brasil'),(8, 1, 'Canadá'),(9, 1, 'Chile'),(10, 1, 'Colômbia'),(11, 1, 'Costa Rica'),(12, 1, 'Cuba'),(13, 1, 'Dominica'),
                  (14, 1, 'Equador'),(15, 1, 'El Salvador'),(16, 1, 'Estados Unidos'),(17, 1, 'Granada'),(18, 1, 'Guatemala'),(19, 1, 'Guiana'),(20, 1, 'Haiti'),(21, 1, 'Honduras'),(22, 1, 'Jamaica'),(23, 1, 'México'),(24, 1, 'Nicarágua'),(25, 1, 'Panamá'),(26, 1, 'Paraguai'),
                  (27, 1, 'Peru'),(28, 1, 'República Dominicana'),(29, 1, 'Santa Lúcia'),(30, 1, 'São Cristóvão e Neves'),(31, 1, 'São Vicente e Granadinas'),(32, 1, 'Suriname'),(33, 1, 'Trindade e Tobago'),(34, 1, 'Uruguai'),(35, 1, 'Venezuela'),(36, 2, 'Albânia'),(37, 2, 'Andorra'),
                  (38, 2, 'Áustria'),(39, 2, 'Bielorrússia'),(40, 2, 'Bélgica'),(41, 2, 'Bósnia e Herzegovina'),(42, 2, 'Bulgária'),(43, 2, 'Croácia'),(44, 2, 'Chipre'),(45, 2, 'Chéquia'),(46, 2, 'Dinamarca'),(47, 2, 'Estónia'),(48, 2, 'Finlândia'),(49, 2, 'França'),
                  (50, 2, 'Alemanha'),(51, 2, 'Grécia'),(52, 2, 'Hungria'),(53, 2, 'Islândia'),(54, 2, 'Irlanda'),(55, 2, 'Itália'),(56, 2, 'Letónia'),(57, 2, 'Liechtenstein'),(58, 2, 'Lituânia'),(59, 2, 'Luxemburgo'),(60, 2, 'Malta'),(61, 2, 'Moldávia'),(62, 2, 'Mónaco'),(63, 2, 'Montenegro'),
                  (64, 2, 'Países Baixos'),(65, 2, 'Macedónia do Norte'),(66, 2, 'Noruega'),(67, 2, 'Polónia'),(68, 2, 'Portugal'),(69, 2, 'Roménia'),(70, 2, 'Rússia'),(71, 2, 'San Marino'),(72, 2, 'Sérvia'),(73, 2, 'Eslováquia'),(74, 2, 'Eslovénia'),(75, 2, 'Espanha'),(76, 2, 'Suécia'),
                  (77, 2, 'Suíça'),(78, 2, 'Ucrânia'),(79, 2, 'Reino Unido'),(80, 2, 'Vaticano'),(81, 3, 'Afeganistão'),(82, 3, 'Arménia'),(83, 3, 'Azerbaijão'),(84, 3, 'Bahrein'),(85, 3, 'Bangladexe'),(86, 3, 'Butão'),(87, 3, 'Brunei'),(88, 3, 'Camboja'),(89, 3, 'China'),(90, 3, 'Geórgia'),
                  (91, 3, 'Índia'),(92, 3, 'Indonésia'),(93, 3, 'Irão'),(94, 3, 'Iraque'),(95, 3, 'Israel'),(96, 3, 'Japão'),(97, 3, 'Jordânia'),(98, 3, 'Cazaquistão'),(99, 3, 'Kuwait'),(100, 3, 'Quirguizistão'),(101, 3, 'Laos'),(102, 3, 'Líbano'),(103, 3, 'Malásia'),(104, 3, 'Maldivas'),(105, 3, 'Mongólia'),
                  (106, 3, 'Myanmar'),(107, 3, 'Nepal'),(108, 3, 'Coreia do Norte'),(109, 3, 'Omã'),(110, 3, 'Paquistão'),(111, 3, 'Palestina'),(112, 3, 'Filipinas'),(113, 3, 'Catar'),(114, 3, 'Arábia Saudita'),(115, 3, 'Singapura'),(116, 3, 'Coreia do Sul'),(117, 3, 'Sri Lanca'),(118, 3, 'Síria'),
                  (119, 3, 'Tajiquistão'),(120, 3, 'Tailândia'),(121, 3, 'Timor-Leste'),(122, 3, 'Turquia'),(123, 3, 'Turquemenistão'),(124, 3, 'Emirados Árabes Unidos'),(125, 3, 'Usbequistão'),(126, 3, 'Vietname'),(127, 3, 'Iémen'),(128, 4, 'Argélia'),(129, 4, 'Angola'),(130, 4, 'Benim'),(131, 4, 'Botsuana'),
                  (132, 4, 'Burquina Fasso'),(133, 4, 'Burundi'),(134, 4, 'Cabo Verde'),(135, 4, 'Camarões'),(136, 4, 'República Centro-Africana'),(137, 4, 'Chade'),(138, 4, 'Comores'),(139, 4, 'República Democrática do Congo'),(140, 4, 'República do Congo'),(141, 4, 'Costa do Marfim'),
                  (142, 4, 'Djibuti'),(143, 4, 'Egito'),(144, 4, 'Guiné Equatorial'),(145, 4, 'Eritreia'),(146, 4, 'Eswatini'),(147, 4, 'Etiópia'), (148, 4, 'Gabão'),(149, 4, 'Gâmbia'),(150, 4, 'Gana'),(151, 4, 'Guiné'),(152, 4, 'Guiné-Bissau'),(153, 4, 'Quénia'),(154, 4, 'Lesoto'),
                  (155, 4, 'Libéria'),(156, 4, 'Líbia'),(157, 4, 'Madagáscar'),(158, 4, 'Maláui'),(159, 4, 'Mali'),(160, 4, 'Mauritânia'),(161, 4, 'Maurícia'),(162, 4, 'Marrocos'),(163, 4, 'Moçambique'),(164, 4, 'Namíbia'),(165, 4, 'Níger'),(166, 4, 'Nigéria'),(167, 4, 'Ruanda'),(168, 4, 'São Tomé e Príncipe'),
                  (169, 4, 'Senegal'),(170, 4, 'Seicheles'),(171, 4, 'Serra Leoa'),(172, 4, 'Somália'),(173, 4, 'África do Sul'),(174, 4, 'Sudão do Sul'),(175, 4, 'Sudão'),(176, 4, 'Tanzânia'),(177, 4, 'Togo'),(178, 4, 'Tunísia'),(179, 4, 'Uganda'),(180, 4, 'Zâmbia'),(181, 4, 'Zimbábue'),(182, 5, 'Austrália'),(183, 5, 'Fiji'),(184, 5, 'Quiribáti'),(185, 5, 'Ilhas Marshall'),(186, 5, 'Micronésia'),(187, 5, 'Nauru'),
                  (188, 5, 'Nova Zelândia'),(189, 5, 'Palau'),(190, 5, 'Papua-Nova Guiné'),(191, 5, 'Samoa'),(192, 5, 'Ilhas Salomão'),(193, 5, 'Tonga'),(194, 5, 'Tuvalu'),(195, 5, 'Vanuatu')]

   paises_regiao = {pais: regiao for id_pais, regiao, pais in dados}
   for pais,id_regiao in paises_regiao.items():
     cursor.execute("INSERT INTO Pais(id_regiao, nome) VALUES (?,?);",(id_regiao,pais))
   conn.commit()

def criar_tabelas(nome):
# Conectar à base de dados (cria o arquivo se não existir)
  if os.path.exists('cinema_database.db'):
        print(f"A base de dados já existe. Conexão estabelecida.")
        return sqlite3.connect('cinema_database.db')
    
    # Se não existir, cria a base de dados e as tabelas
  print(f"A criar a base de dados  pela primeira vez...")
  conn = sqlite3.connect("cinema_database.db")
  cursor = conn.cursor()

# Ativar o suporte a chaves estrangeiras no SQLite
  cursor.execute("PRAGMA foreign_keys = ON;")

# 1. Tabela Genero
  cursor.execute("""
CREATE TABLE IF NOT EXISTS Genero (
    id_genero INTEGER PRIMARY KEY AUTOINCREMENT,
    descricao VARCHAR(30) NOT NULL
);
""")

# 2. Tabela Regiao
  cursor.execute("""
CREATE TABLE IF NOT EXISTS Regiao (
    id_regiao INTEGER PRIMARY KEY AUTOINCREMENT,
    nome VARCHAR(30) NOT NULL
);
""")

# 3. Tabela Pais
  cursor.execute("""
CREATE TABLE IF NOT EXISTS Pais (
    id_pais INTEGER PRIMARY KEY AUTOINCREMENT,
    nome VARCHAR(30) NOT NULL,
    id_regiao INTEGER,
    CONSTRAINT FK_pais_regiao FOREIGN KEY (id_regiao) REFERENCES Regiao(id_regiao)
);
""")

# 4. Tabela Cliente
  cursor.execute("""
CREATE TABLE IF NOT EXISTS Cliente (
    id_cliente INTEGER PRIMARY KEY AUTOINCREMENT,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    telefone VARCHAR(20) NOT NULL UNIQUE,
    id_pais INTEGER,
    data_nascimento DATE NOT NULL,
    estado VARCHAR(20) DEFAULT 'Ativo' CHECK (estado IN ('Ativo', 'Inativo')),
    CONSTRAINT FK_pais_cliente FOREIGN KEY (id_pais) REFERENCES Pais(id_pais)
);
""")

# 5. Tabela Ator
  cursor.execute("""
CREATE TABLE IF NOT EXISTS Ator (
    id_ator INTEGER PRIMARY KEY AUTOINCREMENT,
    nome VARCHAR(100) NOT NULL,
    data_nascimento DATE NOT NULL,
    id_pais INTEGER,
    CONSTRAINT FK_ator_pais FOREIGN KEY (id_pais) REFERENCES Pais(id_pais)
);
""")

# 6. Tabela Produtora
  cursor.execute("""
CREATE TABLE IF NOT EXISTS Produtora (
    id_produtora INTEGER PRIMARY KEY AUTOINCREMENT,
    nome VARCHAR(100) NOT NULL,
    id_pais INTEGER,
    data_fundacao DATE NOT NULL,
    telefone VARCHAR(20) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    CONSTRAINT FK_produtora_pais FOREIGN KEY (id_pais) REFERENCES Pais(id_pais)
);
""")

# 7. Tabela Filme
  cursor.execute("""
CREATE TABLE IF NOT EXISTS Filme (
    id_filme INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo VARCHAR(100) NOT NULL,
    ano INTEGER NOT NULL CHECK (ano >= 1910),
    duracao INT NOT NULL CHECK (duracao > 0),
    id_genero INTEGER,
    id_produtora INTEGER,
    preco FLOAT CHECK (preco >= 0),
    CONSTRAINT FK_filme_genero FOREIGN KEY (id_genero) REFERENCES Genero(id_genero),
    CONSTRAINT FK_filme_produtora FOREIGN KEY (id_produtora) REFERENCES Produtora(id_produtora)
);
""")

# 8. Tabela Transmissao
  cursor.execute("""
CREATE TABLE IF NOT EXISTS Transmissao (
    id_transmissao INTEGER PRIMARY KEY AUTOINCREMENT,
    id_filme INTEGER,
    id_cliente INTEGER,
    duracao INT NOT NULL,
    data_transmissao DATE NOT NULL,
    preco_compra FLOAT CHECK (preco_compra >= 0),
    CONSTRAINT FK_transm_cliente FOREIGN KEY (id_cliente) REFERENCES Cliente(id_cliente),
    CONSTRAINT FK_transm_filme FOREIGN KEY (id_filme) REFERENCES Filme(id_filme)
);
""")

# 9. Tabela Feedback
  cursor.execute("""
CREATE TABLE IF NOT EXISTS Feedback (
    id_feedback INTEGER PRIMARY KEY AUTOINCREMENT,
    id_filme INTEGER,
    id_cliente INTEGER,
    classificacao FLOAT NOT NULL CHECK (classificacao BETWEEN 1 AND 5),
    CONSTRAINT FK_feed_cliente FOREIGN KEY (id_cliente) REFERENCES Cliente(id_cliente),
    CONSTRAINT FK_feed_filme FOREIGN KEY (id_filme) REFERENCES Filme(id_filme)
);
""")

# 10. Tabela Filme_Ator (Tabela de Associação N:M)
  cursor.execute("""
CREATE TABLE IF NOT EXISTS Filme_Ator (
    id_filme_ator INTEGER PRIMARY KEY AUTOINCREMENT,
    id_filme INTEGER,
    id_ator INTEGER,
    CONSTRAINT FK_filme_ator_filme FOREIGN KEY (id_filme) REFERENCES Filme(id_filme),
    CONSTRAINT FK_filme_ator_ator FOREIGN KEY (id_ator) REFERENCES Ator(id_ator)
);
""")
  conn.commit()
  conn.close()

"""
conn = criar_tabelas('cinema_database.db')
cursor = conn.cursor()
if  not cursor.execute("SELECT 1 FROM Genero"): inserir_generos()
if  not cursor.execute("SELECT 1 FROM Genero"): inserir_paises()
if  not cursor.execute("SELECT 1 FROM Regiao"): inserir_regioes()
print("Base de dados e tabelas criadas com sucesso no SQLite!")
"""
