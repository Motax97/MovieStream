import sqlite3
import datetime
import io
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from tkinter import ttk,messagebox,filedialog


def descarregar_fatura(item_id, nome_tabela,valores):

        id_pagamento,id_filme,filme,genero,data,preco,e = valores[:7]
        conn = sqlite3.connect('cinema_database.db')
        cursor = conn.cursor()
        cursor.execute(f"SELECT c.id_cliente,c.nome,c.email,c.telefone,c.data_nascimento FROM Pagamentos p JOIN Cliente c ON c.id_cliente = p.id_cliente WHERE id_pagamento={id_pagamento}")
        dados = cursor.fetchall()
        conn.close()
        id_cliente,nome,email,telefone,nasc=dados[0]

        pdf_buffer = io.BytesIO()
        c = canvas.Canvas(pdf_buffer, pagesize=A4)
        width, height = A4
        c.setTitle(f'Fatura_A{id_pagamento}.pdf')
        c.setFillColor(colors.HexColor('#FF3434'))
        c.rect(0, height - 90, width, 100, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.drawImage("C:/Users/bruno/Documents/APZ+4-Técnico Especialista em Programação e SI/UC00618-Criar aplicações em linguagem de programação Python/movie_streaming/fotos/cinema-movie-camera.webp",  15, height - 80, width=60, height=60, preserveAspectRatio=True, mask='auto')
        c.setFont('Helvetica-Bold', 24)
        c.drawString(90, height - 50, 'MovieStream')
        c.setFont('Helvetica', 11)
        c.drawString(90, height - 70, 'Fatura / Recibo de pagamento')

        c.setFillColor(colors.black)
        c.setStrokeColor(colors.HexColor('#d1d5db'))
        c.roundRect(35, height - 245, width - 70, 125, 10, stroke=1, fill=0)
        c.roundRect(35, height - 410, width - 70, 140, 10, stroke=1, fill=0)
        c.roundRect(35, height - 590, width - 70, 145, 10, stroke=1, fill=0)

        c.setFont('Helvetica-Bold', 12)
        c.drawString(50, height - 140, 'Dados da fatura')
        _draw_label_value(c, 'Nº da fatura:', f'FA-{int(id_pagamento):05d}', 50, height - 165)
        _draw_label_value(c, 'Data de emissao:',datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S"), 50, height - 185)
        _draw_label_value(c, 'Data de pagamento:',data, 50, height - 205)
        _draw_label_value(c, 'Estado:',"Pago" , 50, height - 225)

        c.setFont('Helvetica-Bold', 12)
        c.drawString(50, height - 285, 'Dados do cliente')
        _draw_label_value(c, 'Nº de cliente:',id_cliente, 50, height - 310)
        _draw_label_value(c, 'Cliente:',nome, 50, height - 330)
        _draw_label_value(c, 'Email:', email, 50, height - 350)
        _draw_label_value(c, 'Nº de telemóvel:', telefone, 50, height - 370)
        _draw_label_value(c, 'Data de nascimento:', nasc, 50, height - 390)

        c.setFont('Helvetica-Bold', 12)
        c.drawString(50, height - 460, 'Dados do filme')
        _draw_label_value(c, 'ID do Filme:',id_filme, 50, height - 485)
        _draw_label_value(c, 'Filme:',filme , 50, height - 505)
        _draw_label_value(c, 'Género:', genero, 50, height - 525)
        #self._draw_label_value(c, 'Produtora:', r, 50, height - 350)
        #self._draw_label_value(c, 'Duracao:', r, 50, height - 350)

        c.setFont('Helvetica-Bold', 12)
        c.drawRightString(width - 50, height - 720, f'Total pago: {preco} €')

        c.setFont('Helvetica', 9)
        c.setFillColor(colors.HexColor('#6b7280'))
        c.drawString(40, 35, 'Documento gerado automaticamente pelo sistema MovieStream.')
        c.drawRightString(width - 40, 35, 'Obrigado pela sua preferência.')

        c.save()
        pdf_buffer.seek(0)

# 3. Abrir a janela de diálogo para o utilizador escolher onde guardar o ficheiro
        caminho_ficheiro = filedialog.asksaveasfilename(initialfile=f'fatura_F{id_pagamento}.pdf',defaultextension=".pdf",filetypes=[("Documentos PDF", "*.pdf"), ("Todos os Ficheiros", "*.*")])

# 4. Se o utilizador não cancelou a janela, grava o ficheiro no disco
        if caminho_ficheiro:
         try:
          with open(caminho_ficheiro, 'wb') as f:
            f.write(pdf_buffer.getvalue())
          messagebox.showinfo("Sucesso", "Fatura descarregada com sucesso!")
         except Exception as e:
          messagebox.showerror("Erro", f"Não foi possível guardar o ficheiro:\n{e}")

# Opcional: fechar o buffer para libertar memória
        pdf_buffer.close()

def _draw_label_value(c, label, value, x, y, label_width=140):
        c.setFont('Helvetica-Bold', 10)
        c.drawString(x, y, label)
        c.setFont('Helvetica', 10)
        c.drawString(x + label_width, y, str(value))