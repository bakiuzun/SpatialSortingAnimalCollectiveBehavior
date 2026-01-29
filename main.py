import arcade
import random
import math
from utils import *
import time

WIDTH = 1200
HEIGHT = 800
N = 20
# Classe animal qui représente l'individu, tous les attributs sont présent
class Animal(arcade.Sprite):
    def __init__(self, x, y):
        super().__init__("fish3.png", scale=0.2)
        self.center_x = x
        self.center_y = y
        self.theta = 40
        #self.angle = random.uniform(0, 360)
        self.angle = 90 # Field of perception
        self.direction = [
        math.cos(math.radians(random.uniform(0, 360))),
        -math.sin(math.radians(random.uniform(0, 360)))
        ]
        self.num = 0
        self.radius = max(self.width,self.height) / 2
        self.taille = self.radius*2
        self.anglemort = 360-self.angle
       
        self.speed = int(self.radius * 5) 
        self.zr = int(self.radius * 1)
        self.zo = self.zr + int(self.radius * 1)
        self.za = self.zo + int(self.radius * 8)
        self.error = 0.05

        self.reaction_time = 0.1
        self.timer = 0.0
        self.sleeping = 0

    


    def test(self,grid):
        comportement(self,grid)

    def compute_new_direction(self,grid):
        dir_ideal = comportement(self, grid)

        # l'angle entre la direction actuelle et la direction ideale
        angle = angle_vec(self.direction, dir_ideal)


        gaussian =  0 #random.gauss(0.0,self.error)

        # si l'angle est inférieure à l'angle de rotation max
        if angle <= self.theta:
            self.direction = dir_ideal
        else:
            # Produit vectoriel pour trouver le sens de rotation
            cross = self.direction[0] * dir_ideal[1] - self.direction[1] * dir_ideal[0]
            
            # cross > 0 : tourner à gauche (anti-horaire)
            # cross < 0 : tourner à droite (horaire)
            theta_rad = math.radians(self.theta if cross > 0 else -self.theta)
            theta_rad += gaussian
            x, y = self.direction
            self.direction = [
                x * math.cos(theta_rad) - y * math.sin(theta_rad),
                x * math.sin(theta_rad) + y * math.cos(theta_rad)
            ]
        
        # Normaliser pour éviter les dérives numériques
        self.direction = normaliser(self.direction)

        # Faire tourner l'angle vers la direction prise
        self.angle = math.degrees(math.atan2(-self.direction[1], self.direction[0]))


    def update(self, dt, grid,use_module=True):
        # la direction ideal
        #self.test(grid)

        if time.time() - self.sleeping > self.reaction_time:
            self.compute_new_direction(grid)
            self.sleeping = time.time()

        # Fair bouger l'animal
        self.center_x += self.direction[0] * self.speed * dt
        self.center_y += self.direction[1] * self.speed * dt

        # Gestion des bords : demi-tour complet (180°) si on touche un bord
        if use_module:
            if self.center_x < 0 or self.center_x > WIDTH or self.center_y < 0 or self.center_y > HEIGHT:
                # Demi-tour complet : inverser les deux composantes
                self.direction[0] = -self.direction[0]
                self.direction[1] = -self.direction[1]

                # Garder l'animal dans les limites
                self.center_x = max(0, min(WIDTH, self.center_x))
                self.center_y = max(0, min(HEIGHT, self.center_y))

                # Mettre à jour l'angle du sprite
                self.angle = math.degrees(math.atan2(-self.direction[1], self.direction[0]))
       
       

# Classe qui permet de lancer la simulation, c'est la fenêtre principale de la simulation
class Sim(arcade.Window):
    def __init__(self):
        super().__init__(WIDTH, HEIGHT, "Simulation")

        self.show_zones = True
        
        self.p_group,self.m_group = None,None
        self.debug_font_size = 14
        self.hud_margin = 12
        self.hud_width = 340
        self.hud_height = 120

        # optional: smooth values so they don't jitter
        self.p_group_smooth = (0.0, 0.0)
        self.m_group_smooth = (0.0, 0.0)
        self.smooth_alpha = 0.15  # 0=no smoothing, 1=instant

        # Créer la liste d'animaux
        self.animals = arcade.SpriteList()
        
        # Background en sprite
        self.background = arcade.Sprite("background1.jpg")
        self.background.center_x = WIDTH // 2
        self.background.center_y = HEIGHT // 2
        self.background.width = WIDTH
        self.background.height = HEIGHT

        # SpriteList obligatoire en Arcade 3.x (alpha)
        self.bg_list = arcade.SpriteList()
        self.bg_list.append(self.background)
        
        # Créer les animaux
        for i in range(N):
            animal = Animal(0, 0)
            self.animals.append(animal)

        # Initialiser en cercle (décommenter pour activer)
        self.animals = init_circle(
            self.animals,
            center_x=WIDTH//2,
            center_y=HEIGHT//2,
            radius=340,
            clockwise=True
        )
        
        self.grid = remplir_grille(self.animals)
        #self.animals = change_param(self.animals, 0.0, 0, param="speed")
        
        # modifie les param de chaque indiv pour voir l'impact du param sur l'indiv
        #self.animals = change_param(self.animals, 0.0, 20, param="speed")
        self.nb_step = 0 
        
    def draw_zones(self):
        """Dessine les zones pour tous les animaux"""
        for animal in self.animals:
            # Zone d'attraction (bleu clair)
            arcade.draw_circle_outline(
                animal.center_x, animal.center_y, 
                animal.za, 
                arcade.color.BLUE, 
                1
            )
            
            # Zone d'orientation (vert)
            arcade.draw_circle_outline(
                animal.center_x, animal.center_y, 
                animal.zo, 
                arcade.color.GREEN, 
                1
            )
            
            # Zone de répulsion (rouge)
            arcade.draw_circle_outline(
                animal.center_x, animal.center_y, 
                animal.zr, 
                arcade.color.RED, 
                2
            )
            
            # Angle mort (optionnel)
            self.draw_blind_angle(animal)
    
    def draw_direction_arrow(self, animal):
        """Flèche simple"""
        arrow_length = 40
        
        end_x = animal.center_x + animal.direction[0] * arrow_length
        end_y = animal.center_y + animal.direction[1] * arrow_length
        
        arcade.draw_line(
            animal.center_x, animal.center_y,
            end_x, end_y,
            arcade.color.YELLOW, 4
        )

    def draw_blind_angle(self, animal):
        """Dessine l'angle mort derrière l'animal"""
        
        # Direction DERRIÈRE = inverser la direction actuelle
        behind_x = -animal.direction[0]
        behind_y = -animal.direction[1]
        
        # Angle de la direction derrière
        behind_angle = math.atan2(behind_y, behind_x)
        
        # L'angle mort fait animal.anglemort degrés DERRIÈRE
        half_alpha = math.radians(animal.anglemort / 2)
        
        # Les bords de l'angle mort
        angle_start = math.degrees(behind_angle - half_alpha)
        angle_end = math.degrees(behind_angle + half_alpha)
        
        # Dessiner l'arc
        arcade.draw_arc_filled(
            animal.center_x, animal.center_y,
            animal.za * 2, animal.za * 2,
            (128, 128, 128, 80),
            angle_start, angle_end
        )
        
        # Lignes de bord
        end_x1 = animal.center_x + animal.za * math.cos(behind_angle - half_alpha)
        end_y1 = animal.center_y + animal.za * math.sin(behind_angle - half_alpha)
        end_x2 = animal.center_x + animal.za * math.cos(behind_angle + half_alpha)
        end_y2 = animal.center_y + animal.za * math.sin(behind_angle + half_alpha)
        
        arcade.draw_line(
            animal.center_x, animal.center_y,
            end_x1, end_y1,
            arcade.color.DARK_GRAY, 2
        )
        arcade.draw_line(
            animal.center_x, animal.center_y,
            end_x2, end_y2,
            arcade.color.DARK_GRAY, 2
        )

    def draw_grid(self):
        for i in range(len(self.animals)):
            animal = self.animals[i]
            left = animal.center_x - animal.radius 
            right = animal.center_x + animal.radius
            top = animal.center_y + animal.radius
            bottom = animal.center_y - animal.radius
            
            arcade.draw_lbwh_rectangle_outline(left,bottom,right-left,top-bottom,color=arcade.color.AERO_BLUE)

            zmax = max(animal.za, animal.zo, animal.zr)   
            za = [i for i in range(-(zmax//int(animal.taille))-1, (zmax//int(animal.taille) +2 ))]
            
            for dx in za:
                for dy in za:
                    left = animal.center_x + dx*animal.taille - animal.radius
                    right = animal.center_x + dx*animal.taille + animal.radius 
                    top = animal.center_y + dy*animal.taille + animal.radius
                    bottom =  animal.center_y + dy*animal.taille - animal.radius 

                    arcade.draw_lbwh_rectangle_outline(left,bottom,right-left,top-bottom,color=arcade.color.AERO_BLUE)
            
    def on_draw(self):
        self.clear(arcade.color.BLUE)

        self.bg_list.draw()

        for animal in self.animals:
            self.draw_direction_arrow(animal)
            self.draw_num(animal)

        if self.show_zones:
            self.draw_zones()  

        self.animals.draw()
        self.draw_hud()
        self.draw_center()
        #self.draw_grid() ## debug 

    def _lerp2(self, a, b, t):
        return (a[0] * (1 - t) + b[0] * t, a[1] * (1 - t) + b[1] * t)

    def draw_vector_arrow(self, origin_x, origin_y, vec, length=45, color=arcade.color.WHITE, thickness=3):
        """Draw a vector arrow from an origin."""
        vx, vy = vec
        # if vec is near zero, just draw a small dot
        if abs(vx) < 1e-8 and abs(vy) < 1e-8:
            arcade.draw_circle_filled(origin_x, origin_y, 3, color)
            return

        end_x = origin_x + vx * length
        end_y = origin_y + vy * length
        arcade.draw_line(origin_x, origin_y, end_x, end_y, color, thickness)

        # simple arrow head
        angle = math.atan2(end_y - origin_y, end_x - origin_x)
        head_len = 10
        left = angle + math.radians(150)
        right = angle - math.radians(150)

        arcade.draw_line(end_x, end_y,
                         end_x + head_len * math.cos(left),
                         end_y + head_len * math.sin(left),
                         color, thickness)

        arcade.draw_line(end_x, end_y,
                         end_x + head_len * math.cos(right),
                         end_y + head_len * math.sin(right),
                         color, thickness)

    def draw_hud(self):
        x0 = self.hud_margin
        y0 = HEIGHT - self.hud_margin
        w = self.hud_width
        h = self.hud_height

        left = x0
        right = x0 + w
        top = y0
        bottom = y0 - h

        arcade.draw_lrbt_rectangle_filled(
            left, right, bottom, top, (0, 0, 0, 160)
        )
        arcade.draw_lrbt_rectangle_outline(
            left, right, bottom, top, arcade.color.WHITE, 2
        )

        # Values
        p = self.p_group_smooth if self.p_group is not None else (0.0, 0.0)
       
        p_norm = math.hypot(p[0], p[1])


        # Text
        arcade.draw_text(f"P_group = ({p[0]:+.3f}, {p[1]:+.3f})  |P|={p_norm:.3f}",
                         x0 + 10, y0 - 28, arcade.color.WHITE, self.debug_font_size)

        arcade.draw_text(f"M_group =  {self.m_group:.3f}",
                         x0 + 10, y0 - 52, arcade.color.WHITE, self.debug_font_size)

        arcade.draw_text("Arrows: P (yellow) / M (cyan)",
                         x0 + 10, y0 - 76, arcade.color.LIGHT_GRAY, self.debug_font_size)

        # Draw arrows inside the panel (small coordinate area)
        origin_x = x0 + 60
        origin_y = y0 - 105

        # small axis cross
        arcade.draw_line(origin_x - 25, origin_y, origin_x + 25, origin_y, arcade.color.GRAY, 1)
        arcade.draw_line(origin_x, origin_y - 25, origin_x, origin_y + 25, arcade.color.GRAY, 1)

        self.draw_vector_arrow(origin_x, origin_y, p, length=35, color=arcade.color.YELLOW, thickness=3)
    
    def draw_num(self, animal):
        # Afficher le numéro au-dessus de l'animal
        arcade.draw_text(
            str(animal.num),
            animal.center_x,
            animal.center_y + 20,  # Décalage vers le haut
            arcade.color.WHITE,
            font_size=12,
            anchor_x="center"
        )

    def draw_center(self):
        c_group = compute_c(self.animals)
        d_group = compute_d(self.animals)
        
        arcade.draw_circle_filled(
                c_group[0], c_group[1], 
                6, 
                arcade.color.YELLOW, 
                1
        )

        self.draw_vector_arrow(c_group[0], c_group[1], d_group, length=50, color=arcade.color.YELLOW, thickness=3)
  

    def on_update(self, dt):
        
        self.nb_step += 1 
        
        
        if self.nb_step > 5000:
            self.animals.update(dt,self.grid,use_module=False)
        else:
            self.animals.update(dt, self.grid)
        
        self.grid = remplir_grille(self.animals)
        
        self.p_group = compute_p(self.animals)
        self.m_group = compute_m(self.animals,WIDTH,HEIGHT)

        self.n_groups = compute_fragmentation(self.animals, max(self.animals[0].za,self.animals[0].zo))
        
        position(self.animals)

        if self.p_group is not None:
            self.p_group_smooth = self._lerp2(self.p_group_smooth, self.p_group, self.smooth_alpha)
      
     
      

Sim()
arcade.run()