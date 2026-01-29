import csv
import subprocess
import os
import sys

# On importe Animal pour lire les valeurs par défaut 
from simulation import Animal

# Liste des coefficients de variation (pourcentages de la valeur de base)
# Exemple : 0.1 = sigma de 10% de la valeur par défaut
COEFFS_VARIATION = [0.1, 0.2, 0.3, 0.4, 0.5, 0.7] 

# Paramètres à tester
config_params = ["speed", "theta", "zr", "zo", "za", "error"]

# Liste des tailles de population à tester
tailles_N = [20, 50, 100, 200]
NB_RUNS = 30

def run_experiment():
    # Création d'un dossier pour les résultats
    if not os.path.exists("resultats_synthese"):
        os.makedirs("resultats_synthese")

    # On crée un animal "témoin" pour connaître les valeurs par défaut
    temoin = Animal(0, 0)

    for param in config_params:
        # Calcul des sigmas 
        valeur_base = getattr(temoin, param)
        
        # Si la valeur est 0 (comme zr parfois), on définit une liste manuelle ou un sigma fixe
        if valeur_base == 0:
            sigmas = [0, 2, 5, 10]
        else:
            sigmas = [round(valeur_base * c, 2) for c in COEFFS_VARIATION]

        for n in tailles_N:
            results_file = f"resultats_synthese/results_{param}_N{n}.csv"
            print(f"\n--- Étude : {param} (Base: {valeur_base}) | Taille N : {n} ---")
            
            with open(results_file, "w", newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["sigma", "run", "corr_pos", "corr_dist"])
                
                # Forcer l'écriture de l'en-tête immédiatement
                f.flush()

                for sigma in sigmas:
                    print(f"  Sigma {sigma} : ", end="", flush=True)
                    for run in range(NB_RUNS):
                        cmd = ["python", "simulation.py", str(n), param, str(sigma)]
                        
                        try:
                            # Utilisation de errors='ignore' pour éviter les crashs de décodage
                            output = subprocess.check_output(cmd).decode('utf-8', errors='ignore')
                            
                            if "RESULT:" in output:
                                # Extraction propre de la ligne de résultat
                                for line in output.split('\n'):
                                    if line.startswith("RESULT:"):
                                        res = line.replace("RESULT:", "").strip().split(",")
                                        writer.writerow([sigma, run, res[0], res[1]])
                                        
                                        # --- ÉCRITURE EN TEMPS RÉEL ---
                                        f.flush() # Vide le buffer dans le fichier
                                        # ------------------------------
                                        
                                        print(".", end="", flush=True)
                                        break
                        except Exception as e:
                            print(f"\nErreur sur {param} N{n} Sigma{sigma} Run{run} : {e}")
                    
                    print(" OK")

if __name__ == "__main__":
    run_experiment()