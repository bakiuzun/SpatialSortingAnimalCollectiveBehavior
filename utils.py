import math
import random
import csv
import os


# on coupe l'espace 2D en grille de taille 10*10
# donc on a une fenetre de taille 1200*800
# ce qui fait une grille de 120*80 case (120 cols, 80 rows)
# Et dans chaque case, on met les animaux se trouvant dans cette case.
def remplir_grille(liste_animal):
    grid = {}
    for animal in liste_animal:
        cell = (animal.center_x // animal.taille, animal.center_y // animal.taille)
        if cell not in grid:
            grid[cell] = []
        grid[cell].append(animal)
    # ok donc ici pour chaque case on remplit les animaux qui dans la case 
    # comme sa quand on va chercher voisins proche on va juste regarder ceux qui sont dans la case. 
    return grid

# renvoie l'angle entre 2 vecteur, compris entre 0 et 180 (par symétrie)
def angle_vec(dir1, dir2):
    # Produit scalaire : A·B = |A||B|cos(θ)
    dot_product = (dir1[0] * dir2[0] + 
                   dir1[1] * dir2[1])
    
    # Normes des vecteurs
    norm_1 = math.sqrt(dir1[0]**2 + dir1[1]**2)
    norm_2 = math.sqrt(dir2[0]**2 + dir2[1]**2)
    
    # Éviter division par zéro
    if norm_1 == 0 or norm_2 == 0:
        return 0

    # Cosinus de l'angle entre les deux vecteurs
    cos_angle = dot_product / (norm_1 * norm_2)
    
    # Clamp pour éviter erreurs d'arrondi
    cos_angle = max(-1, min(1, cos_angle))
    
    # on récupère l'angle avec arcos, puis on convertit en degré
    angle = math.degrees(math.acos(cos_angle))

    return angle


# Permet de savoir si le voisin se trouve dans l'angle mort de l'animal
# Pour cela on calcule le vecteur direction de l'animal vers le voisin
# et regarde l'angle que cela fait avec la direction propre à l'animal
def angle_mort(animal, voisin):
    # Vecteur direction vers le voisin
    direction_voisin = (
        voisin.center_x - animal.center_x,
        voisin.center_y - animal.center_y
    )

    # Direction de l'animal 
    direction = animal.direction

    angle = angle_vec(direction, direction_voisin)
    
    return angle > (180 - animal.anglemort / 2)

# Permet de normaliser un vecteur
def normaliser(vecteur):
    norm = math.sqrt(vecteur[0]**2 + vecteur[1]**2)
    if norm > 0:
        return [vecteur[0]/norm, vecteur[1]/norm]
    return [0, 0]


# renvoie la liste des voisins se trouvant dans la zr, zo et za.
# on sait que zr < zo < za, donc on regarde tous les voisins qui se trouvent 
# dans le cercle za, puis on filtrera après 
def voisinage(animal, grid):
    voisin_r = []
    voisin_o = []
    voisin_a = []
    zmax = int(max(animal.za, animal.zo, animal.zr))
    # on vérifie toutes les cases inférieure au rayon d'attraction
   
    za = [i for i in range(-(zmax//int(animal.taille))-1, (zmax//int(animal.taille) +2 ))]
    
    cellx,celly = animal.center_x // animal.taille, animal.center_y // animal.taille
    
    for dx in za:
        for dy in za:
            neighbor_cell = (cellx + dx, celly + dy)
            # si il y a personne dedans, ne pas regarder. 
            if neighbor_cell in grid:
                 
                 for voisin in grid[neighbor_cell]:
                    #Logique
                   
                    if voisin != animal:
                        # on vérifie s'il est dans l'angle mort
                        if not angle_mort(animal, voisin):
                            direction_voisin = (
                                voisin.center_x - animal.center_x,
                                voisin.center_y - animal.center_y
                            )
                            
                            # on obtient la distance entre l'animal et le voisin
                            distance = math.sqrt(direction_voisin[0]**2 + direction_voisin[1]**2) 
                           
                            if distance < max(animal.radius,animal.zr) + animal.radius:
                                
                                voisin_r.append(voisin)
                            
                            elif animal.zo < animal.za:
                                
                                #zone d'orientation  
                                if  distance < max(animal.radius,animal.zo) + animal.radius:
                                    voisin_o.append(voisin)
                                #zone d'attraction
                                elif  distance <= max(animal.radius,animal.za) + animal.radius:
                                  
                                    voisin_a.append(voisin)
                                    
                            elif animal.zo == animal.za:
                                 #zone d'orientation et attraction
                                if  distance <= max(animal.radius,animal.zo) + animal.radius:
                                    voisin_o.append(voisin)
                                    #voisin_a.append(voisin)
                            else:
                                 #zone d'attraction  
                                if  distance <= max(animal.radius,animal.za) + animal.radius:
                                    
                                    voisin_a.append(voisin)
                                #zone d'orientation
                                elif  distance < max(animal.radius,animal.zo) + animal.radius:
                                    voisin_o.append(voisin)

    return voisin_r, voisin_o, voisin_a


# Comportement d'un invididu défini dans l'article selon les voisins 
# se trouvent dans chacune des zone avec chacune leur priorité
def comportement(animal, grid):
    voisin_r, voisin_o, voisin_a = voisinage(animal, grid)

    # S'il y a des voisins dans la zone de repulsion
    if len(voisin_r) > 0:
        dr = [0,0]
        for voisin in voisin_r:
            rij = [voisin.center_x - animal.center_x,
                    voisin.center_y - animal.center_y]
            dist = math.sqrt(rij[0]**2 + rij[1]**2) 
            if dist > 0:
                dr[0] += rij[0] / (dist)
                dr[1] += rij[1] / (dist)
        if dr != [0,0]:
            return normaliser([-dr[0], -dr[1]])
        else:
            return animal.direction
    
    # S'il y a des voisins dans la zone d'attraction ou d'orientation
    elif len(voisin_o) > 0 or len(voisin_a) > 0:
        da = [0,0]
        do = [0,0]
        
        for voisin in voisin_a:
            
            rij = [voisin.center_x - animal.center_x,
                    voisin.center_y - animal.center_y]
            dist = math.sqrt(rij[0]**2 + rij[1]**2) 
            if dist > 0:
                da[0] += rij[0] / dist
                da[1] += rij[1] / dist
        
        for voisin in voisin_o:
            do[0] += voisin.direction[0]
            do[1] += voisin.direction[1]
        
        # seulement voisin dans zone d'orientation
        if len(voisin_a) == 0:
            if do != [0,0]:
                return normaliser(do)
            else:
                return animal.direction
        
        # seulement voisin dans zone d'attraction
        if len(voisin_o) == 0:
            if da != [0,0]:
                return normaliser(da)
            else:
                return animal.direction
        
         # les deux
        if  do != [0,0] or da != [0,0]:
            do_norm = do
            da_norm = da
            combined = [0.5*do_norm[0] + 0.5*da_norm[0],
                       0.5*do_norm[1] + 0.5*da_norm[1]]
            return normaliser(combined)
        else:
            return animal.direction
    
    # Aucun voisins
    else:
        return animal.direction    


def compute_d(animal):
    x = sum([a.direction[0] for a in animal])
    y = sum([a.direction[1] for a in animal])
    
    # d_group : direction moyenne (vecteur)
    d_group = [x/len(animal), y/len(animal)]

    return d_group

def compute_c(animal):
    c_group = [sum([a.center_x for a in animal]) / len(animal), sum([a.center_y for a in animal]) / len(animal)]
    # c_group position moyenne des individus
    return c_group

def compute_p(animal):
    ## direction global 
    # je regarde pour chaque animal sa direction normalisé (sans magnitude) 
    # je fait la somme, si grande somme -> il sont aligné, sinon la somme 'sanulle et donc non aligné

    # on normalise avant car dans le papier, "v" représente unit direction vector 
    # dans le code, le vecteur direction est déjà normaliser dans "update" donc je somme directement 
   
    x = sum([a.direction[0] for a in animal])
    y = sum([a.direction[1] for a in animal])
    
    p_group = [x/len(animal),y/len(animal)]
    return p_group

def compute_m(animals, width, height):
    # Centre du groupe (pas besoin de normaliser par width/height)
    c_group = [
        sum(a.center_x for a in animals) / len(animals),
        sum(a.center_y for a in animals) / len(animals)
    ]
    
    m_group = 0
    
    for animal in animals:
        # Vecteur du centre vers l'animal
        r_ic = [animal.center_x - c_group[0], animal.center_y - c_group[1]]
        
      
        norm = math.sqrt(r_ic[0]**2 + r_ic[1]**2)
        if norm > 0:
            r_ic = [r_ic[0] / norm, r_ic[1] / norm]
        else:
            continue  # L'animal est au centre exact
        
        # Cross product 2D : r_ic × v = r_ic_x * v_y - r_ic_y * v_x
        cross = r_ic[0] * animal.direction[1] - r_ic[1] * animal.direction[0]
        m_group += cross
    
    return abs(m_group) / len(animals)

def position(animal):
    c_group = compute_c(animal)
    d_group = compute_d(animal)
    all_dist = []
    for i in range(len(animal)):
        # Vecteur de c_group vers l'animal
        vec = [animal[i].center_x - c_group[0], animal[i].center_y - c_group[1]]
        # Produit scalaire avec d_group
        dist = vec[0] * d_group[0] + vec[1] * d_group[1]
        all_dist.append((dist, i))  # Tuple (distance, index)
    
    # Trier par distance décroissante (plus grande distance = devant)
    all_dist.sort(reverse=True, key=lambda x: x[0])
    
    # Attribuer la position (num) à chaque animal
    for position_rank, (dist, animal_index) in enumerate(all_dist):
        animal[animal_index].num = position_rank
    
    return animal


def change_param(animal, moyenne, sigma, param="speed"):
    # on modifie un param à l'aide d'une gaussienne centrée en moyenne avec pour écart-type sigma
    # et l'attribut pris en compte est param
    for a in animal:
        valeur_actuelle = getattr(a, param)  # Récupère a.speed (ou autre)
        nouvelle_valeur = valeur_actuelle + random.gauss(moyenne, sigma)
        setattr(a, param, nouvelle_valeur)  # Modifie a.speed (ou autre)
    
    return animal

#    Enregistre la position (num) et la valeur du paramètre de chaque animal 
#   dans un fichier CSV pour analyse ultérieure.
def get_animal_stat(animal_list, param="speed", name=""):
    if not os.path.exists("all_csv"):
        os.makedirs("all_csv")

    # Génération dynamique du nom du fichier
    
    filename = f"pos_{param}_{name}.csv"
    filepath = os.path.join("all_csv", filename)

    with open(filepath, mode='w', newline='') as file:
        writer = csv.writer(file)
        
        # En-tête : Position (num) et le nom du paramètre étudié
        writer.writerow(["position_num", param])
        
        for a in animal_list:
            # Récupération de la valeur (ex: a.speed, a.za, a.zo...)
            stat_valeur = getattr(a, param)
            # Position calculée par utils.position()
            position_rang = a.num
            
            writer.writerow([position_rang, stat_valeur])

    return animal_list


# Rendre le monde plus modulaire
def stop_modulaire(animal_list):
    for a in animal_list:
        a.modulaire = False


def compute_fragmentation(animals, ra):
    """
    Retourne le nombre de groupes distincts (1 = pas de fragmentation)
    CODE GPT tres bien fait
    """
    n = len(animals)
    
    parent = list(range(n))
    
    def find(x):
        if parent[x] != x: 
            parent[x] = find(parent[x])
        return parent[x]
    
    def union(x, y):
        px, py = find(x), find(y)
        if px != py:
            parent[px] = py
    
    for i in range(n):
        for j in range(i + 1, n):
            
            if can_perceive(animals[i], animals[j], ra):
                union(i, j)
    
    
    n_groups = len(set(find(i) for i in range(n)))
    return n_groups


def can_perceive(animal_i, animal_j, ra):
    """
    Vérifie si animal_i peut percevoir animal_j
    - Distance ≤ ra
    - Pas dans l'angle mort (cone de (360-alpha)° derrière)
    """
    # Vecteur de i vers j
    dx = animal_j.center_x - animal_i.center_x
    dy = animal_j.center_y - animal_i.center_y
    distance = math.hypot(dx, dy)
    
    # Trop loin ?
    if distance > ra or distance == 0:

        return False
    
    return  angle_mort(animal_i, animal_j) == False


def init_circle(animal_list, center_x, center_y, radius, clockwise=True):
    """
    Initialise les animaux en cercle avec une direction tangentielle pour tourner en rond.
    
    Args:
        animal_list: Liste des animaux à positionner
        center_x: Coordonnée x du centre du cercle
        center_y: Coordonnée y du centre du cercle
        radius: Rayon du cercle de formation
        clockwise: True pour sens horaire, False pour sens antihoraire
    
    Returns:
        La liste des animaux modifiée
    """
    n = len(animal_list)
    
    for i, animal in enumerate(animal_list):
        # Angle pour cet animal (réparti uniformément sur le cercle)
        angle = (2 * math.pi * i) / n
        
        # Position sur le cercle
        animal.center_x = center_x + radius * math.cos(angle)
        animal.center_y = center_y + radius * math.sin(angle)
        
        # Direction tangentielle (perpendiculaire au rayon)
        # Pour sens horaire: rotation de -90° du vecteur radial
        # Pour sens antihoraire: rotation de +90° du vecteur radial
        if clockwise:
            # Sens horaire: (-sin(angle), cos(angle))
            animal.direction = [-math.sin(angle), math.cos(angle)]
        else:
            # Sens antihoraire: (sin(angle), -cos(angle))
            animal.direction = [math.sin(angle), -math.cos(angle)]
        
        # Normaliser la direction (devrait déjà être normalisée mais par sécurité)
        animal.direction = normaliser(animal.direction)
        
        # Mettre à jour l'angle d'affichage
        animal.angle = math.degrees(math.atan2(-animal.direction[1], animal.direction[0]))
    
    return animal_list