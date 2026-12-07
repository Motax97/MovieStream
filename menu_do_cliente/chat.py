import sqlite3
import threading
import time
import tkinter as tk
from tkinter import ttk,scrolledtext, Canvas,simpledialog, messagebox, filedialog
from datetime import datetime
from PIL import Image, ImageTk
import os
import shutil
import pygame
from moviepy import VideoFileClip
import fitz
import tempfile
import numpy as np
import sounddevice as sd
import wave
import contextlib
from scipy.io.wavfile import write
from menu_do_cliente.multimedia.video import abrir_visualizacao_video
from menu_do_cliente.multimedia.doc import abrir_visualizacao_documento
from menu_do_cliente.multimedia.imagem import abrir_visualizacao_imagem

pygame.mixer.init()
 
class ChatMessenger(tk.Frame):

    def __init__(self, master, id_utilizador, id_destinatario):
        super().__init__(master)
        self.master = master
        self.id_utilizador = id_utilizador
        self.id_destinatario = id_destinatario
        self.anexos_pendentes = []
        self.referencias_imagens = (
            []
        )
        # Guarda o ID da última mensagem recebida para buscar apenas as novas
        self.id_ultima_mensagem = 0
        self.inicializar_banco()
        self.labels_reacoes = {}
        self.rowconfigure(0, weight=1)
        self.columnconfigure(1, weight=3)  # Área do chat (expansível)
        self.gravando = False
        self.frames_audio = []
        self.fs = 44100 
        self.audio_atual = None
        self.audio_pausado = False
        self.lbl_audio_ativo = None
        self.duracao_ativa = ""

        # Cria os dois contentores principais
        self.frame_lateral = tk.Frame(self, bg="#e0e0e0",width=280)
        self.frame_lateral.grid(row=0, column=0, sticky="ns")
        self.frame_lateral.grid_propagate(False)  # Mantém a largura fixa de 220px

      #  self.frame_chat = tk.Frame(self)
       # self.frame_chat.grid(row=0, column=1, sticky="nsew")
        # Configura a interface gráfica
       # self.rowconfigure(0, weight=1)
       # self.columnconfigure(0, weight=1)
      #  self.criar_layout_lateral()
        self.criar_widgets()
        # Ativa a thread de escuta em segundo plano
        self.escutando = True
        self.thread_escuta = threading.Thread(
            target=self.verificar_mensagens, daemon=True
        )
        self.thread_escuta.start()
        
    def criar_layout_lateral(self):
          self.frame_lateral.rowconfigure(1, weight=1)
          self.frame_lateral.columnconfigure(0, weight=1)
  
        # Título do painel
          lbl_titulo = tk.Label(self.frame_lateral, text="Conversas", bg="#e0e0e0", font=("Segoe UI", 11, "bold"))
          lbl_titulo.grid(row=0, column=0, pady=10, padx=10, sticky="nsew")
  
        # Lista de conversas abertas
          self.lista_conversas = tk.Listbox(self.frame_lateral, font=("Segoe UI", 10), bd=0, highlightthickness=0,width=1)
          self.lista_conversas.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
          self.lista_conversas.bind("<<ListboxSelect>>", self.trocar_conversa)

        # Botões para abrir (nova) ou remover conversa
          frame_botoes = tk.Frame(self.frame_lateral, bg="#e0e0e0")
          frame_botoes.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 10))
          frame_botoes.columnconfigure(0, weight=1)
          frame_botoes.columnconfigure(1, weight=1)

          btn_nova = ttk.Button(frame_botoes, text="+ Nova", command=self.abrir_nova_conversa)
          btn_nova.grid(row=0, column=0, sticky="ew", padx=(0, 3))

          btn_remover = ttk.Button(frame_botoes, text="- Remover", command=self.remover_conversa)
          btn_remover.grid(row=0, column=1, sticky="ew", padx=(3, 0))
        
    def inicializar_banco(self):
        conn = sqlite3.connect("cinema_database.db")
        cursor = conn.cursor()
        cursor.execute("""SELECT id_mensagem FROM mensagens WHERE (remetente_id = ? AND destinatario_id = ?)""",( self.id_destinatario,self.id_utilizador),)
        conn.close()

    def formatar_data_hora(self, timestamp_str):
      data_msg = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
      agora = datetime.now()
    
      dias_diferenca = (agora.date() - data_msg.date()).days
      hora_minuto = data_msg.strftime("%H:%M")
    
      if dias_diferenca == 0:
        return f"Hoje às {hora_minuto}"
    
      elif dias_diferenca == 1:
        return f"Ontem às {hora_minuto}"
    
      elif 2 <= dias_diferenca <= 7:
        dias_semana = [ "Segunda-feira", "Terça-feira", "Quarta-feira",  "Quinta-feira", "Sexta-feira", "Sábado", "Domingo" ]
        dia_str = dias_semana[data_msg.weekday()]
        return f"{dia_str} às {hora_minuto}"
    
      elif dias_diferenca <= 365:
        meses = [ "jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
        mes_str = meses[data_msg.month - 1]
        return f"{data_msg.day:02d} de {mes_str} às {hora_minuto}"
    
      else:
        return data_msg.strftime("%H:%M:%S - %d/%m/%Y")
    """
    def trocar_conversa(self, event):
        selecao = self.lista_conversas.curselection()
        if selecao:
            item = self.lista_conversas.get(selecao[0])
            # Atualiza self.id_destinatario com base no item escolhido e recarrega as mensagens

    def abrir_nova_conversa(self):
        # Podes abrir uma janela simples (simpledialog) para pedir o ID/Nome do cliente
        # e inserir na lista com: self.lista_conversas.insert(tk.END, nome_cliente)
        pass

    def remover_conversa(self):
        selecao = self.lista_conversas.curselection()
        if selecao:
            self.lista_conversas.delete(selecao[0])

    
    def alternar_audio(self, caminho, label_widget, duracao_total):
   
    # Se já estiver a tocar, para a reprodução
     if pygame.mixer.music.get_busy():
        pygame.mixer.music.stop()
        label_widget.config(text=f"▶️ Áudio ({duracao_total})")
        return

     try:
        pygame.mixer.music.load(caminho)
        pygame.mixer.music.play()
        self.atualizar_tempo_audio(label_widget, duracao_total)
     except Exception as e:
        label_widget.config(text="❌ Erro ao reproduzir")
    """
    def alternar_audio(self, caminho, lbl, duracao):
    # Caso 1: Clicou no MESMO áudio que está a tocar ou pausado
     if self.audio_atual == caminho and pygame.mixer.music.get_busy() or self.audio_pausado:
        if self.audio_atual == caminho:
            if not self.audio_pausado:
                # Pausar o áudio
                pygame.mixer.music.pause()
                self.audio_pausado = True
                lbl.config(text=f"⏸ Pausado ({duracao})", fg="#f1c40f")
                self.atualizar_tempo_audio(lbl, duracao)
            else:
                # Retomar o áudio
                pygame.mixer.music.unpause()
                self.audio_pausado = False
                lbl.config(text=f"🔊 A reproduzir ({duracao})", fg="#2ecc71")
                self.atualizar_tempo_audio(lbl, duracao)
            return

    # Caso 2: Clicou num NOVO áudio (ou o anterior já terminou)
     self.parar_audio_anterior()
    
     pygame.mixer.music.load(caminho)
     pygame.mixer.music.play()
    
     self.audio_atual = caminho
     self.audio_pausado = False
     self.lbl_audio_ativo = lbl
     self.duracao_ativa = duracao
     lbl.config(text=f"🔊 A reproduzir ({duracao})", fg="#2ecc71")
     self.atualizar_tempo_audio(lbl, duracao)
    
    # Verifica periodicamente se o áudio chegou ao fim
     self.verificar_fim_audio()
  
    def atualizar_tempo_audio(self, label_widget, duracao_total):
     """Atualiza o cronómetro na mensagem enquanto o áudio estiver a tocar."""
     if pygame.mixer.music.get_busy():
        # get_pos() devolve o tempo decorrido em milissegundos
        ms_decorridos = pygame.mixer.music.get_pos()
        seg_decorridos = max(0, ms_decorridos // 1000)
        minutos = seg_decorridos // 60
        segundos = seg_decorridos % 60
        
        label_widget.config(text=f"⏹️ {minutos:02d}:{segundos:02d} / {duracao_total}")
        # Volta a chamar esta função após 500ms sem bloquear o Tkinter
        label_widget.after(500, lambda: self.atualizar_tempo_audio(label_widget, duracao_total))
     else:
        # Quando o áudio termina, repõe o estado inicial
        label_widget.config(text=f"▶️ Áudio ({duracao_total})")
   
    def parar_audio(self, lbl, duracao):
      pygame.mixer.music.stop()
      self.audio_atual = None
      self.audio_pausado = False
      lbl.config(text=f"▶ Áudio ({duracao})", fg="white")

    def parar_audio_anterior(self):
      pygame.mixer.music.stop()
      self.audio_pausado = False
      if self.lbl_audio_ativo:
        try:
            self.lbl_audio_ativo.config(text=f"▶ Áudio ({self.duracao_ativa})", fg="white")
        except tk.TclError:
            pass  # Caso o widget já tenha sido destruído

    def verificar_fim_audio(self):
    # Se não está a tocar e não está pausado, significa que terminou naturalmente
      if self.audio_atual and not pygame.mixer.music.get_busy() and not self.audio_pausado:
        self.parar_audio_anterior()
        self.audio_atual = None
      elif self.audio_atual:
        # Volta a verificar passado 500ms
        self.lbl_audio_ativo.after(500, self.verificar_fim_audio)


    def alternar_gravacao(self):
     if not self.gravando:
        self.iniciar_gravacao()
     else:
        self.parar_gravacao()

    def iniciar_gravacao(self):
     self.gravando = True
     self.frames_audio = []
     self.btn_audio.config(text="⏹️", fg="red")
    
    # Grava em segundo plano para não bloquear a interface Tkinter
     threading.Thread(target=self._loop_gravacao, daemon=True).start()

    def _loop_gravacao(self):
      def callback(indata, frames, time, status):
        if self.gravando:
            self.frames_audio.append(indata.copy())

      with sd.InputStream(samplerate=self.fs, channels=1, callback=callback):
        while self.gravando:
            sd.sleep(100)

    def parar_gravacao(self):
     self.gravando = False
     self.btn_audio.config(text="🎤", fg="black")
    
     if self.frames_audio:
        audio_completo = np.concatenate(self.frames_audio, axis=0)
        
        # Cria um ficheiro temporário .wav
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav", prefix="audio_")
        write(temp_file.name, self.fs, audio_completo)
        temp_file.close()
        
        # Adiciona diretamente à sua lista existente de anexos pendentes
        self.anexos_pendentes.append(temp_file.name)
        self.atualizar_preview_anexos()
   
    def obter_duracao_audio(self,caminho):
     """Calcula a duração de um ficheiro .wav e devolve no formato MM:SS."""
     try:
        with contextlib.closing(wave.open(caminho, 'r')) as f:
            frames = f.getnframes()
            taxa = f.getframerate()
            duracao_segundos = int(frames / float(taxa))
            minutos = duracao_segundos // 60
            segundos = duracao_segundos % 60
            return f"{minutos:02d}:{segundos:02d}"
     except Exception:
        return "--:--"


    def criar_widgets(self):
      
        #self.frame_chat.rowconfigure(0, weight=1)
        #self.frame_chat.columnconfigure(0, weight=1)
        #self.frame_chat.columnconfigure(1, weight=0)

        self.area_chat = scrolledtext.ScrolledText(
            self, 
            wrap=tk.WORD, 
            state='disabled', 
            bg="#f5f5f5", 
            font=("Segoe UI", 10)
        )
        self.scroll_x = tk.Scrollbar(self, orient="horizontal", command=self.area_chat.xview)
        self.scroll_x.grid(row=1, column=0, columnspan=2, padx=10, pady=(0, 10), sticky="ew")
    
    # 3. Configure o area_chat para atualizar a posição da barra horizontal
        self.area_chat.configure(xscrollcommand=self.scroll_x.set)

        self.area_chat.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")

        self.area_chat.tag_config("eu", foreground="blue", justify="right",font=("Segoe UI", 10, "bold"))
        self.area_chat.tag_config("outro", foreground="green", justify="left",font=("Segoe UI", 10, "bold"))
        self.area_chat.tag_config("sistema", foreground="red")

        self.frame_preview = tk.Frame(self, bg="#e0e0e0", height=20)
        self.frame_preview.grid(padx=5)

        self.campo_texto = ttk.Entry(self, font=("Segoe UI", 10))
        self.campo_texto.grid(row=2, column=0, padx=(10, 5), pady=10, sticky="ew")
        self.campo_texto.bind("<Return>", lambda event: self.enviar_mensagem())
 
        self.frame_citacao = tk.Frame(self, bg="#e0e0e0")
        self.frame_citacao.columnconfigure(0, weight=1) 
        self.lbl_citacao = tk.Label(self.frame_citacao, text="", bg="#e0e0e0", fg="#333333", anchor="w",font=("Segoe UI", 9, "italic"))
        self.lbl_citacao.grid(row=0, column=0, sticky="ew", padx=(8, 5), pady=4)

        self.btn_cancelar_citacao = tk.Button(self.frame_citacao, text="X", command=self.cancelar_citacao, bd=0, bg="#e0e0e0", fg="red", cursor="hand2")
        self.btn_cancelar_citacao.grid(row=0, column=1, sticky="e", padx=8)

        self.frame_citacao.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=(5, 0))
        self.frame_citacao.grid_remove()

        self.botao_enviar = ttk.Button(self, text="Enviar", command=self.enviar_mensagem)
        self.botao_enviar.grid(row=2, column=1, padx=(5, 10), pady=10, sticky="w")
        
        self.btn_emoji = tk.Button(self, text="😀", command=self.abrir_seletor_emojis)
        self.btn_emoji.grid(row=3, column=1, padx=(5, 10), pady=10, sticky="w")

        self.btn_anexo = tk.Button(self, text="📎", command=self.selecionar_ficheiro)
        self.btn_anexo.grid(row=3, column=0, padx=(5, 10), sticky="w")
        
        self.btn_audio = tk.Button(self, text="🎤", command=self.alternar_gravacao)
        self.btn_audio.grid(row=3, column=2, padx=(5, 10), pady=10, sticky="w")


        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=0)

    def selecionar_ficheiro(self):
      ficheiros = filedialog.askopenfilenames(
            title="Selecionar ficheiros ou imagens",
            filetypes=[  ("Todos os ficheiros", "*.*"), ("Imagens", "*.png *.jpg *.jpeg *.gif *.avif *.pdf"), ], )
      if ficheiros:

        self.anexos_pendentes.extend(ficheiros)
        self.atualizar_preview_anexos()

    def remover_anexo(self, caminho):
      """Remove um anexo específico da lista de pendentes e atualiza a pré-visualização."""
      if caminho in self.anexos_pendentes:
        self.anexos_pendentes.remove(caminho)
      self.atualizar_preview_anexos()


    def atualizar_preview_anexos(self):
    # Limpa os anexos antigos
     for widget in self.frame_preview.winfo_children():
        widget.destroy()

    # Se não houver anexos, esconde a barra
     if not self.anexos_pendentes:
        self.frame_preview.grid_remove()
        return

    # Mostra a barra na linha 1 da janela principal
     self.frame_preview.grid(row=1, column=0, columnspan=4, sticky="ew", padx=10, pady=(0, 5))

    # Cria os cartões de cada anexo lado a lado usando grid
     for idx, caminho in enumerate(self.anexos_pendentes):
        nome = os.path.basename(caminho)
        
        item_frame = tk.Frame(self.frame_preview, bg="#e0e0e0", padx=6, pady=2, bd=1, relief="solid")
        item_frame.grid(row=0, column=idx, padx=4, pady=2, sticky="w")

        # Nome do ficheiro
        lbl_nome = tk.Label(item_frame, text=f"📎 {nome}", bg="#e0e0e0", font=("Arial", 9))
        lbl_nome.grid(row=0, column=0)

        # Cruz vermelha para remover
        btn_remover = tk.Label(item_frame, text="✖", fg="red", bg="#e0e0e0", font=("Arial", 9, "bold"), cursor="hand2", padx=4)
        btn_remover.grid(row=0, column=1)
        btn_remover.bind("<Button-1>", lambda e, c=caminho: self.remover_anexo(c))

  
    def renderizar_anexo(self, parent, caminho, bg_cor):
        ext = os.path.splitext(caminho)[1].lower()
        if ext in [".png", ".jpg", ".jpeg", ".gif",".avif",".pdf",".mp4", ".mkv", ".avi", ".mov",".webp",".jfif",".wav",".txt"] and os.path.exists(caminho):
            try:
                if ext in (".mp4",".mkv",".avi",".mov"):
                   lbl_img = tk.Label( parent, text="🎬 Vídeo (Clique para abrir)", bg=bg_cor,  fg="white", bd=1, relief="groove", padx=10,pady=10,)
                   lbl_img.pack(side="left", padx=3)
                   lbl_img.config(cursor="hand2")

            # Associa o clique do rato para abrir o visualizador de vídeo
                   lbl_img.bind( "<Button-1>",  lambda event, c=caminho: abrir_visualizacao_video(c),  )

                elif ext == ".wav":
                  duracao = self.obter_duracao_audio(caminho)
                
                # Contentor visual do leitor de áudio na mensagem
                  frame_audio = tk.Frame(parent, bg="#2c2c2c", bd=1, relief="groove", padx=8, pady=6)
                  frame_audio.pack(side="left", padx=3)
                
                  lbl_audio = tk.Label(
                    frame_audio,
                    text=f"▶️ Áudio ({duracao})",
                    bg="#2c2c2c",
                    fg="white",
                    font=("Arial", 9, "bold"),
                    cursor="hand2"
                  )
                  lbl_audio.pack()
                
                # Associa o clique para reproduzir/parar o áudio
                  lbl_audio.bind(
                    "<Button-1>",
                    lambda event, c=caminho, lbl=lbl_audio, d=duracao: self.alternar_audio(c, lbl, d)
                  )

                  lbl_audio.bind(
                  "<Button-3>",
                  lambda event, lbl=lbl_audio, d=duracao: self.parar_audio(lbl, d)
                  )
                  

                elif ext == ".pdf":
                # Mostra uma miniatura genérica de PDF ou lê a primeira página
                   doc = fitz.open(caminho)
                   pagina = doc.load_page(0)
                   pix = pagina.get_pixmap(dpi=50) 
                   img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                   doc.close()

            # Força o redimensionamento idêntico ao fluxo de imagens normais
                   img.thumbnail((300, 300))
                   foto = ImageTk.PhotoImage(img)
                   self.referencias_imagens.append(foto)
            
            # Cria o componente visual para o PDF
                   lbl_img = tk.Label(parent, image=foto, bg=bg_cor, bd=1)
                   lbl_img.pack(side="left", padx=3)
                   lbl_img.config(cursor="hand2")
                   lbl_img.bind("<Button-1>", lambda event, caminho=caminho: abrir_visualizacao_documento(caminho))
        
                elif ext in [".png", ".jpg", ".jpeg", ".gif", ".avif", ".webp", ".jfif"]:
                  img = Image.open(caminho)
                  img.thumbnail((300, 300))  # Cria a miniatura (thumbnail)
                  foto = ImageTk.PhotoImage(img)
                  self.referencias_imagens.append(foto)

                  lbl_img = tk.Label(parent, image=foto, bg=bg_cor, bd=1)
                  lbl_img.pack(side="left", padx=3)
                  lbl_img.config(cursor="hand2")
                  lbl_img.bind( "<Button-1>", lambda event, c=caminho: abrir_visualizacao_imagem(c) )     
            except Exception as e:
                print(f"Erro detalhado: {e}")
                tk.Label(  parent, text=f"[Erro na imagem: {os.path.basename(caminho)}]", bg=bg_cor,).pack(anchor="w")
        else:
            nome = os.path.basename(caminho)
            
            tk.Label( parent, text=f"📁 {nome}", font=("Arial", 9, "underline"), fg="blue", bg=bg_cor, ).pack(anchor="w")

    def abrir_seletor_emojis(self):
      janela_emojis = tk.Toplevel(self)
      janela_emojis.title("Emojis")
      janela_emojis.geometry("250x150")

      emojis = ["😀", "😂", "😍", "😎", "😢", "👍", "🙏", "❤️", "🔥", "🎉"]

      for i, emoji in enumerate(emojis):
        btn = tk.Button( janela_emojis,  text=emoji,  font=("Segoe UI Emoji", 12), command=lambda e=emoji: self.campo_texto.insert(tk.END, e) )
        btn.grid(row=i // 5, column=i % 5, padx=5, pady=5)

    def marcar_mensagens_como_lidas(self, id_contacto, id_meu_id):
      conn = sqlite3.connect("cinema_database.db")
      cursor = conn.cursor()

      cursor.execute(""" UPDATE mensagens  SET lida = 1  WHERE remetente_id = ? AND destinatario_id = ? AND lida = 0 """, (id_contacto, id_meu_id))
      conn.commit()

    def adicionar_mensagem_interface(self, id_msg,remetente, conteudo, tag, data_hora):
        conn = sqlite3.connect("cinema_database.db")
        cursor = conn.cursor()
        cursor.execute(f"SELECT nome FROM Cliente WHERE id_cliente = {remetente}")
        nome=cursor.fetchone()[0]
     
        self.area_chat.config(state=tk.NORMAL)
        if remetente==self.id_utilizador:
            tag="eu"
            cor_balao = "#dcf8c6"
            nome_exibir = "Eu"
        else:
            tag="outro"
            cor_balao = "#ffffff"
            nome_exibir = nome

        balao = tk.Frame(self.area_chat, bg=cor_balao, padx=10, pady=6, bd=1, relief="solid")

        lbl_nome = tk.Label( balao, text=nome_exibir, font=("Segoe UI", 8, "bold"), bg=cor_balao, fg="#075e54", justify="left")
        lbl_nome.pack(anchor="w")

        lbl_texto = tk.Label(
        balao, text=conteudo, font=("Segoe UI", 10),
        bg=cor_balao, fg="#000000", justify="left", wraplength=250)
        lbl_texto.pack(anchor="w")

        texto_data = self.formatar_data_hora(data_hora)
        lbl_data = tk.Label( balao, text=texto_data, font=("Segoe UI", 7),  bg=cor_balao,  fg="#555555",  justify="right")
        lbl_data.pack(anchor="e", pady=(2, 0))

        lbl_reacao = tk.Label(balao, text="", font=("Segoe UI", 9), bg=cor_balao)
        lbl_reacao.pack(anchor="w", pady=(2, 0))

# Guarda a referência para atualizar em tempo real
        self.labels_reacoes[id_msg] = lbl_reacao

# Carrega reações já existentes (útil ao abrir o histórico do chat)
        self.atualizar_reacoes_balao(id_msg)
        
        for widget in (balao, lbl_nome,lbl_texto,lbl_data):
          widget.bind("<Button-1>", lambda e, m_id=id_msg, b=balao, l=lbl_texto, r=remetente:  self.mostrar_menu_opcoes(e, m_id, b, l, r))

        inicio = self.area_chat.index(tk.END + "-1c")

        cursor.execute("SELECT caminho FROM anexos WHERE id_mensagem = ?", (id_msg,))
        anexos = cursor.fetchall()

        if anexos:
                frame_anexos = tk.Frame(balao, bg=cor_balao)
                frame_anexos.pack(anchor="w", pady=4)
                for (caminho,) in anexos:
                    self.renderizar_anexo(frame_anexos, caminho, cor_balao)

        self.area_chat.window_create(tk.END, window=balao,padx=10, pady=4)
        self.area_chat.insert(tk.END, "\n")

        self.area_chat.tag_add(tag, inicio, tk.END + "-1c")

        self.area_chat.config(state=tk.DISABLED)

    def atualizar_reacoes_balao(self, id_msg):
      if id_msg not in self.labels_reacoes:
        return

      conn = sqlite3.connect("cinema_database.db")
      cursor = conn.cursor()
      cursor.execute("SELECT reacao, COUNT(*) FROM reacoes WHERE id_mensagem = ? GROUP BY reacao", (id_msg,))
      resultados = cursor.fetchall()
      conn.close()

      if resultados:
        # Formata ex: "👍 2  ❤️ 1"
        texto_reacoes = "  ".join([f"{emoji} {qtd}" if qtd > 1 else emoji for emoji, qtd in resultados])
        self.labels_reacoes[id_msg].config(text=texto_reacoes)
      else:
        self.labels_reacoes[id_msg].config(text="")


    def mostrar_menu_opcoes(self, event, id_msg, balao, lbl_texto, remetente):
      menu = tk.Menu(self.area_chat, tearoff=0)

      emojis = ["👍", "❤️", "😂", "😮", "😢"]
      menu_reagir = tk.Menu(menu, tearoff=0)
      for emoji in emojis:
        menu_reagir.add_command(
            label=emoji, 
            command=lambda e=emoji: self.reagir_mensagem(id_msg, e)
        )
    
      menu.add_cascade(label="Reagir", menu=menu_reagir)
      menu.add_separator()

      menu.add_command(label="Responder / Citar", command=lambda: self.citar_mensagem(lbl_texto))
      menu.add_command(label="Reencaminhar", command=lambda: self.reencaminhar_mensagem(lbl_texto))

      if remetente == self.id_utilizador:
        menu.add_separator()
        menu.add_command(label="Editar no balão", command=lambda: self.editar_no_balao(id_msg, balao, lbl_texto))
        menu.add_command(label="Apagar mensagem", command=lambda: self.apagar_mensagem(id_msg, balao))
        
      menu.tk_popup(event.x_root, event.y_root)

    def reagir_mensagem(self, id_msg, emoji):
      conn = sqlite3.connect("cinema_database.db")
      cursor = conn.cursor()

    # Verifica se este utilizador já colocou este emoji específico nesta mensagem
      cursor.execute("""
        SELECT 1 FROM reacoes 
        WHERE id_mensagem = ? AND id_utilizador = ? AND reacao = ?
      """, (id_msg, self.id_utilizador, emoji))
    
      ja_reagiu = cursor.fetchone()

      if ja_reagiu:
        # Se já existe, remove a reação
        cursor.execute("""
            DELETE FROM reacoes 
            WHERE id_mensagem = ? AND id_utilizador = ? AND reacao = ?
        """, (id_msg, self.id_utilizador, emoji))
      else:
        # Se não existe, adiciona a nova reação
        cursor.execute("""
            INSERT INTO reacoes (id_mensagem, id_utilizador, reacao)
            VALUES (?, ?, ?)
        """, (id_msg, self.id_utilizador, emoji))

      conn.commit()
      conn.close()

    # Atualiza visualmente o balão da mensagem
      self.atualizar_reacoes_balao(id_msg)

    def editar_no_balao(self, id_msg, balao, lbl_texto):
      texto_atual = lbl_texto.cget("text").replace(" (editada)", "")
      lbl_texto.pack_forget()

      frame_edicao = tk.Frame(balao, bg=balao.cget("bg"))
      frame_edicao.pack(anchor="w", fill="x")

      entry_edicao = tk.Entry(frame_edicao, font=("Segoe UI", 10), width=30)
      entry_edicao.insert(0, texto_atual)
      entry_edicao.pack(side="left", padx=(0, 5))
      entry_edicao.focus_set()

      def guardar_edicao(event=None):
        novo_texto = entry_edicao.get().strip()
        frame_edicao.destroy() # Remove o campo e os botões

        if novo_texto and novo_texto != texto_atual:
            texto_final = f"{novo_texto} (editada)"
            lbl_texto.config(text=texto_final)
            
            conn = sqlite3.connect("cinema_database.db")
            cursor = conn.cursor()
            cursor.execute("UPDATE mensagens SET conteudo = ? WHERE id_mensagem = ?", (texto_final, id_msg))
            conn.commit()
            conn.close()

        lbl_texto.pack(anchor="w")

      def cancelar_edicao(event=None):
        frame_edicao.destroy() # Cancela tudo e limpa os botões
        lbl_texto.pack(anchor="w")

      btn_guardar = tk.Button(frame_edicao, text="✔", command=guardar_edicao, font=("Segoe UI", 8))
      btn_guardar.pack(side="left", padx=2)

      btn_cancelar = tk.Button(frame_edicao, text="✖", command=cancelar_edicao, font=("Segoe UI", 8))
      btn_cancelar.pack(side="left")
      
      entry_edicao.bind("<Return>", guardar_edicao)
      entry_edicao.bind("<Escape>", cancelar_edicao)

    def citar_mensagem(self, lbl_texto):
      texto_original = lbl_texto.cget("text").replace(" (editada)", "")
      self.mensagem_citada = texto_original

    # Atualiza o texto e volta a mostrar o widget na grelha
      self.lbl_citacao.config(text=f"A responder a: {texto_original[:30]}...")
      self.lbl_citacao.grid(row=0, column=0, columnspan=2, sticky="w", padx=10, pady=(5, 0))
      self.frame_citacao.grid() # Volta a mostrar a barra na mesma posição
      self.campo_texto.focus()

    def cancelar_citacao(self):
     self.mensagem_citada = None
     self.frame_citacao.grid_remove()

    def cancelar_anexos(self):
     """Limpa a lista de anexos pendentes e atualiza a interface."""
     self.anexos_pendentes.clear()
     self.atualizar_preview_anexos()

    def reencaminhar_mensagem(self, lbl_texto):
     texto_a_enviar = lbl_texto.cget("text").replace(" (editada)", "")

     janela = tk.Toplevel(self.area_chat)
     janela.title("Reencaminhar para...")
     janela.geometry("250x300")

     conn = sqlite3.connect("cinema_database.db")
     cursor = conn.cursor()
     cursor.execute("SELECT id_cliente, nome FROM Cliente WHERE id_cliente != ?", (self.id_utilizador,))
     contactos = cursor.fetchall()
     conn.close()

     for id_dest, nome in contactos:
        btn = tk.Button(
            janela, text=nome, 
            command=lambda d=id_dest: self.confirmar_reencaminhamento(d, texto_a_enviar, janela)
        )
        btn.pack(fill="x", padx=10, pady=4)

    def confirmar_reencaminhamento(self, id_destinatario, texto, janela):
     conn = sqlite3.connect("cinema_database.db")
     cursor = conn.cursor()
     cursor.execute( "INSERT INTO mensagens (remetente_id, destinatario_id, conteudo) VALUES (?, ?, ?)", (self.id_utilizador, id_destinatario, f"↪ Reencaminhada:\n{texto}") )
     conn.commit()
     conn.close()
     janela.destroy()

    def apagar_mensagem(self, id_msg, balao):
     if messagebox.askyesno("Apagar", "Tens a certeza que queres apagar esta mensagem?"):
        balao.destroy()
        conn = sqlite3.connect("cinema_database.db")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM mensagens WHERE id_mensagem = ?", (id_msg,))
        conn.commit()
        conn.close()

    def enviar_mensagem(self):
        conteudo = self.campo_texto.get().strip()
        if not conteudo and not self.anexos_pendentes:
          return

        if hasattr(self, "mensagem_citada") and self.mensagem_citada:
          conteudo_final = f"''{self.mensagem_citada}'' \n{conteudo}"
          self.mensagem_citada = None
          self.lbl_citacao.grid_remove() # Esconde o aviso de citação após enviar
        else:
          conteudo_final = conteudo

        try:
            conn = sqlite3.connect("cinema_database.db")
            cursor = conn.cursor()
            cursor.execute( """INSERT INTO mensagens (remetente_id, destinatario_id, conteudo) VALUES (?, ?, ?)""", (self.id_utilizador, self.id_destinatario, conteudo_final),)
            self.mensagem_citada = None
            self.cancelar_citacao()
            self.id_ultima_mensagem = cursor.lastrowid

            for caminho in self.anexos_pendentes:
             cursor.execute( "INSERT INTO anexos (id_mensagem, caminho) VALUES (?, ?)", (self.id_ultima_mensagem, caminho),)
            # self.remover_anexo_individual()
            conn.commit()
            conn.close()

            self.campo_texto.delete(0, tk.END)
            self.anexos_pendentes.clear()
            self.atualizar_preview_anexos()

        except sqlite3.Error as e:
            self.adicionar_mensagem_interface("Erro", f"Falha ao enviar: {e}", "sistema")

    def nao_lidas(self,remetente,destinatario):
        conn = sqlite3.connect("cinema_database.db")
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM mensagens WHERE remetente_id = ? AND destinatario_id = ? AND lida = 0;",(remetente,destinatario))
        nao_lidas = cursor.fetchone()[0]

        if nao_lidas>0:
          while nao_lidas>0:
                self.master.winfo_toplevel().event_generate("<<NovaMensagem>>")
                nao_lidas-=1
        else:
            return
        
    def verificar_mensagens(self):
        ultimo_id_visto = self.id_ultima_mensagem 
        while self.escutando:
            self.nao_lidas(self.id_destinatario,self.id_utilizador)
            try:
                conn = sqlite3.connect("cinema_database.db")
                cursor = conn.cursor()

                cursor.execute(
                    """
                    SELECT id_mensagem, remetente_id,conteudo,timestamp FROM mensagens 
                    WHERE ((remetente_id = ? AND destinatario_id = ?) OR (remetente_id = ? AND destinatario_id = ?)) AND id_mensagem > ?
                    ORDER BY id_mensagem ASC
                """,
                    ( self.id_utilizador, self.id_destinatario, self.id_destinatario, self.id_utilizador, ultimo_id_visto, ), )
                linhas = cursor.fetchall()
   
                for msg in linhas:
                    # Atualiza o ponteiro da última mensagem processada
                    id_msg, envia_id, conteudo,data_hora = msg
                    self.id_ultima_mensagem = id_msg
                    ultimo_id_visto = max(ultimo_id_visto, id_msg)
                    self.id_ultima_mensagem = ultimo_id_visto

                    self.master.after( 0, self.adicionar_mensagem_interface,id_msg, envia_id,conteudo, self.id_destinatario, data_hora)

                    for id_msg in list(self.labels_reacoes.keys()):
                        self.after(0, self.atualizar_reacoes_balao, id_msg)
                self.marcar_mensagens_como_lidas(self.id_destinatario,self.id_utilizador)
                
                conn.close()
            except sqlite3.Error:
                pass  # Evita crashs caso o banco esteja temporariamente travado por escrita
        self.master.after(2000, self.verificar_mensagens)

"""
root = tk.Tk()
chat = ChatMessenger(root, id_utilizador=365, id_destinatario=367)
chat.pack(fill="both", expand=True)
root.mainloop()
"""
