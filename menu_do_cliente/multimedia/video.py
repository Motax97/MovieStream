import pygame
from moviepy import VideoFileClip
import fitz
import tkinter as tk
import cv2
from tkinter import ttk
from PIL import Image, ImageTk
from menu_do_cliente.estrelas import StarRating
from tkinter import ttk, messagebox,filedialog
import sqlite3

def abrir_popup_feedback(id_pagamento):
    # Cria a janela de pop-up
    popup = tk.Toplevel()
    popup.title("Dar Feedback")
    popup.geometry("300x200")
    
    # Impede a interação com a janela principal enquanto o pop-up estiver aberto
    popup.grab_set()

    tk.Label(popup, text="O que achou do vídeo?", font=("Arial", 11)).pack(pady=10)
    
    caixa_texto = tk.Entry(popup, width=35)
    caixa_texto.pack(pady=5)
    caixa_texto.focus()
    
    nota_selecionada = tk.IntVar(value=0)

    def guardar_avaliacao(nota):
      return nota_selecionada.set(nota)
      
    estrelas_feedback = StarRating(popup, rating=0, interactive=True, command=guardar_avaliacao)
    estrelas_feedback.pack()

    def enviar_e_sair():
        feedback = caixa_texto.get()
        nota = nota_selecionada.get()
        conn = sqlite3.connect("cinema_database.db")
        cursor = conn.cursor()
        cursor.execute("SELECT id_filme,id_cliente FROM Pagamentos WHERE id_pagamento=?",(id_pagamento,))
        dados = cursor.fetchone()
        id_filme,id_cliente = dados
        cursor.execute("INSERT INTO Feedback (id_filme,id_cliente,classificacao,comentario) VALUES (?,?,?,?)",(id_filme,id_cliente,nota,feedback))
        conn.commit()
        conn.close()
        popup.destroy()

    btn_enviar = tk.Button(popup, text="Enviar e Sair", command=enviar_e_sair)
    btn_enviar.pack(pady=15)

def alterar_volume(val):
      volume_atual = float(val) / 100.0 # Converte 0-100 para 0.0-1.0
      pygame.mixer.music.set_volume(volume_atual)

def abrir_visualizacao_video(caminho_video,id_pagamento):
      janela_vid = tk.Toplevel()
      janela_vid.title("Visualizar Vídeo")
      janela_vid.configure(bg="#2d2d2d")
      janela_vid.geometry("800x600") # Aumentado ligeiramente para acomodar os controlos

    # Variáveis de controlo do estado do vídeo
      cap = cv2.VideoCapture(caminho_video)
      if not cap.isOpened():
        tk.Label(janela_vid, text="Erro ao carregar o vídeo com OpenCV.", fg="red", bg="#2d2d2d").pack(pady=20)
        return

      try:
        video_clip = VideoFileClip(caminho_video)
        caminho_audio = "audio_temporario.ogg"
        
        # Extrai apenas o áudio e guarda como MP3
        if video_clip.audio is not None:
            video_clip.audio.write_audiofile(caminho_audio, codec='libvorbis') 
            video_clip.close()
            
            # Carrega e reproduz o áudio no Pygame
        pygame.mixer.music.load(caminho_audio)
        pygame.mixer.music.play()
      except Exception as e:
        print(f"Erro ao processar áudio: {e}")

      total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
      fps = cap.get(cv2.CAP_PROP_FPS)

      if fps <= 0: fps = 24
      delay = int(1000 / fps)

      try:
        pygame.mixer.music.load(caminho_video) 
        pygame.mixer.music.play(-1) # -1 faz o áudio tocar em loop
        # Ajusta o volume inicial com base no slider (ex: 50)
        pygame.mixer.music.set_volume(slider_volume.get() / 100)
      except Exception as e:
        print("Erro ao iniciar áudio:", e)

      is_playing = tk.BooleanVar(value=True)
      user_scrolling = tk.BooleanVar(value=False)
      global current_job
      current_job = [None] # Armazena a execução do .after()

    # 2. Componentes da Interface (Label para o frame e controlos)
      lbl_video = tk.Label(janela_vid, bg="#2d2d2d")
      lbl_video.pack(expand=True, fill="both", padx=20, pady=10)

      frame_controlos = tk.Frame(janela_vid, bg="#2d2d2d")
      frame_controlos.pack(fill="x", padx=20, pady=10)

      lbl_tempo = tk.Label(frame_controlos, text="00:00 / 00:00", bg="#2d2d2d", fg="white", font=("Segoe UI", 10))
      lbl_tempo.pack(side="left", padx=10)

# --- Elemento do Controlo de Volume ---
      lbl_vol = tk.Label(frame_controlos, text="Volume:", bg="#2d2d2d", fg="white", font=("Segoe UI", 10))
      lbl_vol.pack(side="left", padx=5)

      slider_volume = ttk.Scale(frame_controlos, from_=0, to=100, orient="horizontal", command=alterar_volume)
      slider_volume.set(50) 
      slider_volume.pack(side="left", padx=5, fill="x", expand=False)

      btn_play_pause = tk.Button(frame_controlos, text="Pause", width=8, bg="#4CAF50", fg="white", font=("Segoe UI", 10, "bold"))
      btn_play_pause.pack(side="left", padx=5)

      slider_tempo = ttk.Scale(frame_controlos, from_=0, to=total_frames - 1, orient="horizontal")
      slider_tempo.pack(side="left", expand=True, fill="x", padx=10)

    # 3. Lógica de Atualização e Reprodução
      def atualizar_frame():
        global current_job
        if not cap.isOpened():
            return

        # Se o utilizador não estiver a arrastar a barra, avança o vídeo normalmente
        if not user_scrolling.get():
            ret, frame = cap.read()
            if ret:
                # Atualizar a posição do slider
                slider_tempo.config(command="")
                pos_atual = int(cap.get(cv2.CAP_PROP_POS_FRAMES))
                slider_tempo.set(pos_atual)
                slider_tempo.configure(command=ao_arrastar_slider)
                
                tempo_atual_str = converter_frames_para_tempo(pos_atual, fps)
                tempo_total_str = converter_frames_para_tempo(total_frames, fps)
                lbl_tempo.config(text=f"{tempo_atual_str} / {tempo_total_str}")

                mostrar_frame(frame)
            else:
                # Fim do vídeo: para a reprodução
                is_playing.set(False)
                btn_play_pause.config(text="Play")
                pygame.mixer.music.stop() 
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0) # Reseta para o início
                slider_tempo.set(0)
                return

        # Agenda o próximo frame se estiver em modo "Play"
        if is_playing.get():
            current_job = janela_vid.after(delay, atualizar_frame)

      def mostrar_frame(frame):
        # Redimensiona o frame mantendo o aspeto para caber na janela se necessário
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        # Define um tamanho fixo ideal para exibição dentro do Label (ex: 760x450)
        frame = cv2.resize(frame, (760, 450), interpolation=cv2.INTER_AREA)
        
        img = Image.fromarray(frame)
        img_tk = ImageTk.PhotoImage(image=img)
        lbl_video.img_tk = img_tk # Mantém a referência na memória
        lbl_video.config(image=img_tk)

    # 4. Funções dos Controlos (Play, Pause e Scroll)
     
      def alternar_play_pause():
        global current_job
        if is_playing.get():
            is_playing.set(False)
            btn_play_pause.config(text="Play")
            pygame.mixer.music.pause()

            if current_job:
               janela_vid.after_cancel(current_job)
               current_job = None
        else:
            is_playing.set(True)
            btn_play_pause.config(text="Pause")
            pygame.mixer.music.unpause()
            atualizar_frame()
      
      def ao_arrastar_slider(val):
        user_scrolling.set(True)
        frame_alvo = int(float(val))
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_alvo)
        ret, frame = cap.read()
        if ret:
            tempo_atual_str = converter_frames_para_tempo(frame_alvo, fps)
            tempo_total_str = converter_frames_para_tempo(total_frames, fps)
            lbl_tempo.config(text=f"{tempo_atual_str} / {tempo_total_str}")
            mostrar_frame(frame)
      
      def ao_soltar_slider(event):
       global current_job
       user_scrolling.set(False)
    
    # 1. Obter o frame alvo atual do slider
       frame_alvo = int(slider_tempo.get())
    
    # 2. Calcular o tempo equivalente em segundos (Frame atual / FPS)
    # Nota: Garante que a variável 'fps' está acessível ou calcula dinamicamente
       fps = cap.get(cv2.CAP_PROP_FPS)
       if fps <= 0: fps = 24  # Prevenção contra divisão por zero
       tempo_em_segundos = frame_alvo / fps
    
    # 3. Reposicionar o áudio no Pygame
       try:
        # O pygame.mixer.music.play aceita um argumento de início (start) em segundos
        pygame.mixer.music.play(loops=0, start=tempo_em_segundos)
        if not is_playing.get():
            pygame.mixer.music.pause() # Mantém pausado se o vídeo estiver pausado
       except Exception as e:
        print("Erro ao sincronizar áudio:", e)
        
       if is_playing.get():
         atualizar_frame()

      def converter_frames_para_tempo(frame_num, fps):
        total_segundos = int(frame_num / fps) if fps > 0 else 0
        minutos = total_segundos // 60
        segundos = total_segundos % 60
        return f"{minutos:02d}:{segundos:02d}"

    # Bind dos eventos nos controlos
      btn_play_pause.config(command=alternar_play_pause)
      slider_tempo.config(command=ao_arrastar_slider)
      slider_tempo.bind("<ButtonRelease-1>", ao_soltar_slider)

    # Iniciar a reprodução automática
      atualizar_frame()

    # 5. Garantir libertação dos recursos ao fechar a janela
      def fechar_janela():
        global current_job
        pygame.mixer.music.stop()
        if current_job:
            janela_vid.after_cancel(current_job)
        cap.release()
        janela_vid.destroy()

        conn = sqlite3.connect("cinema_database.db")
        cursor = conn.cursor()
        cursor.execute("SELECT id_filme,id_cliente FROM Pagamentos WHERE id_pagamento=?",(id_pagamento,))
        dados = cursor.fetchone()
        id_filme,id_cliente = dados
        cursor.execute("""SELECT EXISTS( SELECT 1 FROM Feedback  WHERE id_cliente = ?  AND id_filme = ?);""",(id_filme,id_cliente))
        existe = cursor.fetchall()
        if not existe:
           abrir_popup_feedback(id_pagamento)

        janela_vid.protocol("WM_DELETE_WINDOW", fechar_janela)