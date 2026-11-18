import tkinter as tk
import math

class StarRating(tk.Canvas):
    def __init__(self, master, rating=0.0, max_stars=5, star_size=30, interactive=False,command=None, **kwargs):
        # Calcula o tamanho do canvas com base no número de estrelas
        width = max_stars * star_size + (max_stars - 1) * 4
        height = star_size
        cursor = "hand2" if interactive else ""
        super().__init__(master, width=width, height=height, bg=kwargs.get('bg', master.cget('bg')), bd=0, highlightthickness=0, cursor=cursor)
        
        self.spacing = 4
        self.rating = rating
        self.max_stars = max_stars
        self.star_size = star_size
        self.interactive = interactive
        self.command = command  # Função opcional chamada ao clicar

        # Eventos do rato (apenas ativos se interactive=True)
        if self.interactive:
            self.bind("<Button-1>", self._on_click)
            self.bind("<Motion>", self._on_hover)
            self.bind("<Leave>", self._on_leave)
        
        self.draw_stars()
    """
    def _calcular_estrelas_por_x(self, x):
        """"""Calcula qual estrela corresponde à posição X do rato.""""""
        bloco = self.star_size + self.spacing
        indice = int(x // bloco) + 1
        # Garante que fica entre 1 e max_stars
        return max(1, min(self.max_stars, indice))
    """
    def _calcular_estrelas_por_x(self, x):
       """Calcula a classificação exata (decimal) correspondente à posição x do rato."""
       bloco = self.star_size + self.spacing
    
    # Determina o índice da estrela atual (0 a max_stars - 1)
       indice_estrela = int(x // bloco)
    
    # Posição do rato dentro do bloco da estrela atual
       x_na_estrela = x % bloco
    
    # Calcula a fração preenchida da estrela (ignora a zona de espaçamento)
       fracao = min(1.0, max(0.0, x_na_estrela / self.star_size))
    
    # Soma as estrelas completas anteriores com a fração atual
       nota = indice_estrela + fracao
       passo = 0.25 
       nota_arredondada = round(nota / passo) * passo
       return round(max(0.0, min(float(self.max_stars), nota_arredondada)), 2)
    
    # Garante que fica entre 0.0 (ou 0.1) e max_stars, arredondado a 2 casas decimais
      # return round(max(0.0, min(float(self.max_stars), nota)), 2)
           # Exemplo para passos de 0.25 (1/4 de estrela). Use 0.5 para meias estrelas.
    def _on_hover(self, event):
        """Pré-visualiza a pontuação ao passar o rato por cima."""
        nota_hover = self._calcular_estrelas_por_x(event.x)
        self.draw_stars(display_rating=nota_hover)

    def _on_leave(self, event):
        """Repõe a pontuação real quando o rato sai das estrelas."""
        self.draw_stars(display_rating=self.rating)

    def _on_click(self, event):
        """Guarda a nova pontuação ao clicar e executa o callback."""
        self.rating = self._calcular_estrelas_por_x(event.x)
        self.draw_stars()

        if self.command:
            self.command(self.rating)

    def _create_star_points(self, cx, cy, r_out, r_in):
        """Calcula os pontos para desenhar uma estrela de 5 pontas."""
        points = []
        # Roda 90 graus para apontar para cima
        start_angle = -math.pi / 2 
        
        for i in range(10):
            angle = start_angle + i * math.pi / 5
            r = r_out if i % 2 == 0 else r_in
            x = cx + r * math.cos(angle)
            y = cy + r * math.sin(angle)
            points.extend([x, y])
        return points

    def draw_stars(self,display_rating=None):
        self.delete("all")
        
        r_out = self.star_size / 2
        r_in = r_out * 0.4  # Proporção interna da estrela
        spacing = 4         # Espaço entre estrelas
        
        for i in range(self.max_stars):
            # Centro de cada estrela
            cx = r_out + i * (self.star_size + spacing)
            cy = r_out
            
            # Determina o preenchimento desta estrela específica (de 0.0 a 1.0)
            star_fill = max(0.0, min(1.0, self.rating - i))
            
            points = self._create_star_points(cx, cy, r_out, r_in)
            
            if star_fill >= 1.0:
                # Estrela totalmente preenchida
                self.create_polygon(points, fill="#FFD700", outline="#DAA520", width=1)
            elif star_fill > 0.0:
                # Estrela parcialmente preenchida (Recorte)
                # 1. Desenha o fundo vazio (cinzento)
                self.create_polygon(points, fill="#E0E0E0", outline="#BDBDBD", width=1)
                
                # 2. Cria uma máscara visível apenas para a parte preenchida
                fill_width = star_fill * self.star_size
                clip_x = (cx - r_out) + fill_width
                
                # Desenha a estrela dourada por cima
                overlap_star = self.create_polygon(points, fill="#FFD700", outline="#DAA520", width=1)
                
                # Cria um retângulo invisível para tapar a parte que não deve ter ouro
                cover_x1 = clip_x
                cover_y1 = cy - r_out - 2
                cover_x2 = cx + r_out + 2
                cover_y2 = cy + r_out + 2
                
                # Oculta a metade direita da estrela dourada com a cor de fundo do catálogo/card
                bg_color = self.cget('bg')
                self.create_rectangle(cover_x1, cover_y1, cover_x2, cover_y2, fill=bg_color, outline=bg_color)
                
                # 3. Desenha apenas a borda cinzenta da parte vazia para manter o contorno perfeito
                self.create_polygon(points, fill="", outline="#BDBDBD", width=1)
            else:
                # Estrela totalmente vazia
                self.create_polygon(points, fill="#E0E0E0", outline="#BDBDBD", width=1)

