import subprocess
import time

# Tailles de groupes à tester
tailles_N = [20, 50, 100, 200]

# Dictionnaire des paramètres avec leur sigma (STD_EXP) suggéré
# On adapte le sigma à l'échelle du paramètre
config_params = {
    "speed": 50,         # Vitesse (moyenne ~105) -> Sigma 30 est significatif
    "za": 100,             # Zone attraction (moyenne ~168) -> Sigma 5-10
    "zo": 100,             # Zone orientation (moyenne ~126) -> Sigma 5-10
    "theta": 60,         # Turning rate (moyenne ~40) -> Sigma 15 degrés
    "error": 0.1        # Bruit (moyenne ~0.2) -> Sigma 0.05 très petit !
}

def run_experiment():
    print("=== Lancement de la campagne d'expériences avec échelles adaptées ===")
    
    for param, sigma in config_params.items():
        print(f"\n--- Paramètre étudié : {param} (Sigma utilisé : {sigma}) ---")
        
        for n in tailles_N:
            print(f"Exécution : N={n}, Param={param}, Sigma={sigma}...")
            
            # On passe les 3 arguments : N, PARAM, STD_EXP
            cmd = ["python", "simulation.py", str(n), param, str(sigma)]
            
            try:
                subprocess.run(cmd, check=True)
            except subprocess.CalledProcessError as e:
                print(f"Erreur sur N={n}: {e}")
            
            time.sleep(1)

if __name__ == "__main__":
    run_experiment()