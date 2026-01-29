import random
import math
from utils import *
import time
from collections import deque
import argparse
import sys
import cv2
from multiprocessing import Pool
import multiprocessing as mp
import pandas as pd 


WIDTH = 1200
HEIGHT = 800
N = 200
# Classe animal qui représente l'individu, tous les attributs sont présent
class Animal():
    def __init__(self, x, y,zo_scale=12,za_scale=14):
        self.center_x = x
        self.center_y = y
        self.theta = 40
        #self.angle = random.uniform(0, 360)
        self.angle = 270 # Field of perception
        self.direction = [
        math.cos(math.radians(random.uniform(0, 360))),
        -math.sin(math.radians(random.uniform(0, 360)))
        ]
        self.num = 0
        self.radius = 21
        self.taille = self.radius*2
        self.anglemort = 360-self.angle
        self.speed = int(self.radius * 3) 
        self.zr = int(self.radius * 1)
        self.zo = self.zr + int(self.radius * zo_scale)
        #self.za = self.zo + int(self.radius * za_scale)
        self.za = int(self.radius * 14) # FIXED HERE!!
        self.error = 0.05

        self.reaction_time = 0.1
        self.timer = 0.0
        self.modulaire = True

    def compute_new_direction(self,grid):
        dir_ideal = comportement(self, grid)

        # l'angle entre la direction actuelle et la direction ideale
        angle = angle_vec(self.direction, dir_ideal)

        gaussian = random.gauss(0.0, self.error)

        # si l'angle est inférieure à l'angle de rotation max
        if angle <= self.theta:
            self.direction = [dir_ideal[0]+gaussian ,dir_ideal[1]+gaussian]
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

    def update(self, dt, grid):  
        self.timer += dt 
        
        if self.timer > self.reaction_time:
            self.compute_new_direction(grid)
            self.timer = 0

        # Fair bouger l'animal
        self.center_x += self.direction[0] * self.speed * dt
        self.center_y += self.direction[1] * self.speed * dt

        # On fait le modulo pour qu'il ne sorte pas du cadre
        if self.modulaire:
            self.center_x %= WIDTH
            self.center_y %= HEIGHT

    def modify_zo(self,zo_scale):
        self.zo = self.zr + self.radius * zo_scale



# Classe qui permet de lancer la simulation, c'est la fenêtre principale de la simulation
class Sim():
    def __init__(self,zo_scale=12,za_scale=14):
    
        self.p_group,self.m_group = None,None
        # Créer la liste d'animaux
        self.animals = []
        self.zo_scale=zo_scale
        self.za_scale=za_scale

        self.p_group_smooth = (0.0, 0.0)
        self.m_group_smooth = (0.0, 0.0)
        self.smooth_alpha = 0.15  # 0=no smoothing, 1=instant
        
        for i in range(N):
            x = random.randint(0, WIDTH)
            y = random.randint(0, HEIGHT)
            
            animal = Animal(x, y,zo_scale,za_scale)
            self.animals.append(animal)

        
        self.grid = remplir_grille(self.animals)
        
       
    def _lerp2(self, a, b, t):
        return (a[0] * (1 - t) + b[0] * t, a[1] * (1 - t) + b[1] * t)
    
    def run(self):
        """
        dt vaut 0.01.
        temp de réaction = 0.1 
        je prend une décision puis je fait tourné 10 fois sans prise de décision puis une décision ect ect
        sa laisse 10 actions. vitesse max est de 105: (radius * 5)
        
        105 * 0.01 -> 1.05 pixel par seconde MAX pour un dt. 10.5 pixel avant de prendre une décision
        donc il ne pourra jamais passé a travers un poisson sans recevoir de répulsion.
        disons dist = 2 * radius = 42 
        j'attend 0.1 s 
        max il parcours 10.5 pixel
        donc dist 31.5 donc en sois il va chevauché mais ne pas dépasser le centre 

        Pour la convergence, on regarde si la moyenne du p_group sur une fenêtre de 200 pas de temps
        S'il elle change peu, alors on dit qu'il y a convergence et on arrête la simulation, sinon on continue.

        Par ailleurs, on met un nombre max d'itération pour ne pas bloquer à l'infini (10**5)
        """
        dt = 0.1
        nb_iter = 0
        modulaire = True

        while True:
            
            if nb_iter > 10000:
                break

            """
            if modulaire and nb_iter > 5000:
                modulaire = False
                for animal in self.animals:animal.modulaire=False
                nb_iter -= 1000
            """
            
            nb_iter += 1

            for animal in self.animals:
                animal.update(dt,self.grid)
            
            self.grid = remplir_grille(self.animals)
            
            self.p_group = compute_p(self.animals)
            self.m_group = compute_m(self.animals,WIDTH,HEIGHT)
        
            self.p_group_smooth = self._lerp2(self.p_group_smooth,self.p_group,self.smooth_alpha)

        nb_fragments = compute_fragmentation(self.animals,max(self.animals[0].za,self.animals[0].zo))

        p_norm = math.sqrt(self.p_group[0]**2 + self.p_group[1]**2)
        p_smooth_norm = math.sqrt(self.p_group_smooth[0]**2 + self.p_group_smooth[1]**2)

        return p_norm,p_smooth_norm,self.m_group,len(self.animals),nb_fragments

    def zo_expe(self):
        dt = 0.1
        
        # Phase 1: INCREASING (de 0.5 à 4)
        print("Phase INCREASING...")
        current_scale = 0.0
        for animal in self.animals:
            animal.modify_zo(current_scale)
        
        nb_iter = 0
        while current_scale <= 4:
            if nb_iter > 0 and nb_iter % 2000 == 0:
                self.save_zo_expe(current_scale, "increasing")
                current_scale += 0.5
                    
                for animal in self.animals:
                    animal.modify_zo(current_scale)
                        
            nb_iter += 1
            for animal in self.animals:
                animal.update(dt, self.grid)
            self.grid = remplir_grille(self.animals)
        
        
        # Phase 2: DECREASING (de 4 à 0.5)
        print("Phase DECREASING...")
        current_scale = 4
        nb_iter = 0
        
        while current_scale >= 0.0:
            if nb_iter > 0 and nb_iter % 2000 == 0:
                self.save_zo_expe(current_scale, "decreasing")
                current_scale -= 0.5
                
                for animal in self.animals:
                    animal.modify_zo(current_scale)
                        
            nb_iter += 1
            for animal in self.animals:
                animal.update(dt, self.grid)
            self.grid = remplir_grille(self.animals)
        

        return None


    def save_zo_expe(self, zo, direction):
        self.p_group = compute_p(self.animals)
        self.m_group = compute_m(self.animals, WIDTH, HEIGHT)
        self.p_group_smooth = self._lerp2(self.p_group_smooth, self.p_group, self.smooth_alpha)

        nb_fragments = compute_fragmentation(self.animals, max(self.animals[0].za, self.animals[0].zo))

        p_norm = math.sqrt(self.p_group[0]**2 + self.p_group[1]**2)
        p_smooth_norm = math.sqrt(self.p_group_smooth[0]**2 + self.p_group_smooth[1]**2)

        result = {
            'zo_scale': zo,
            'za_scale': self.animals[0].za,  # Assumant que tous ont le même za
            'N': len(self.animals),
            'p_group': p_norm,
            'p_group_smooth': p_smooth_norm,
            'm_group': self.m_group,
            'nb_fragments': nb_fragments,
            'direction': direction
        }
        
        # Sauvegarder dans un fichier CSV (append mode)
        df = pd.DataFrame([result])
        df.to_csv(f'hysteresis_resultsN{N}.csv', mode='a', 
                header=not os.path.exists('hysteresis_results.csv'), 
                index=False)

def run_single_experiment(args):
    """Fonction exécutée en parallèle (doit être au niveau module)"""
    zo_scale, za_scale, seed = args
    random.seed(seed)
    sim = Sim(zo_scale=zo_scale, za_scale=za_scale)
    #p_group, p_group_smooth, m_group, n, nb_fragments = sim.run()
    p_group, p_group_smooth, m_group, n, nb_fragments = sim.zo_expe()
    
    return {
        'zo_scale': zo_scale,
        'za_scale': za_scale,
        'N': n,
        'p_group': p_group,
        'p_group_smooth': p_group_smooth,
        'm_group': m_group,
        'nb_fragments': nb_fragments
    }


class Experimenter:
    def __init__(self, output_file="results.csv"):
        self.output_file = output_file
        self.n_workers = 2
        self.results = []
        self.df = pd.DataFrame(columns=['zo_scale', 'za_scale', 'N', 
            'p_group','p_group_smooth', 'm_group', 'nb_fragments'
        ])

    def add_result(self, zo_scale, za_scale, n, p_group,p_group_smooth, m_group, nb_fragments):
        """Ajoute une ligne de résultat."""
        new_row = {
            'zo_scale': zo_scale,
            'za_scale': za_scale,
            'N': n,
            'p_group_smooth': p_group_smooth,
            'p_group': p_group,
            'm_group': m_group,
            'nb_fragments': nb_fragments
        }
        self.df = pd.concat([self.df, pd.DataFrame([new_row])], ignore_index=True)

    def save(self):
        df = pd.DataFrame(self.results)
        df.to_csv(self.output_file, index=False)
        print(f"Sauvegardé: {self.output_file} ({len(df)} lignes)")


    def main(self, nb_experiment=30):
        zo_scales = range(0, 15, 1)  # Utiliser range au lieu de np.arange
        za_scales = range(0, 15, 1)

        # Créer toutes les tâches avec des seeds uniques (int natifs Python)
        tasks = [
            (int(zo), int(za), int(zo * 10000 + za * 100 + exp))
            for zo in zo_scales
            for za in za_scales
            for exp in range(nb_experiment)
        ]

        total_tasks = len(tasks)
        print(f"Lancement de {total_tasks} expériences sur {self.n_workers} workers...")

        with Pool(self.n_workers) as pool:
            for i, result in enumerate(pool.imap_unordered(run_single_experiment, tasks)):
                
                self.results.append(result)
                if (i + 1) % 100 == 0:
                    print(f"Progression: {i + 1}/{total_tasks} ({100 * (i + 1) / total_tasks:.1f}%)")

        self.save()

    def hysterisis_expe(self):
        for i in range(30):
            print("I: ",i)
            sim = Sim()
            sim.zo_expe()
    

experimenter = Experimenter("results200ZODecrease.csv")
experimenter.hysterisis_expe()