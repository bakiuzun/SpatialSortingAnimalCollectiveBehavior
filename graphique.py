import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import glob
import os

def tracer_synthese_globale():
    # On cherche tous les fichiers dans le dossier de résultats
    fichiers = glob.glob("resultats_synthese/results_*.csv")
    
    for fichier in fichiers:
        # Extraire les infos du nom de fichier (ex: speed et 100)
        nom_base = os.path.basename(fichier).replace(".csv", "").split("_")
        param = nom_base[1]
        n_taille = nom_base[2] # "N100"

        df = pd.read_csv(fichier)
        
        # On prépare les données pour Seaborn (format long)
        df_melted = df.melt(id_vars=['sigma', 'run'], 
                            value_vars=['corr_pos', 'corr_dist'],
                            var_name='Metrique', value_name='Spearman')

        plt.figure(figsize=(10, 6))
        
        # Tracer la médiane et l'intervalle 25-75%
        sns.lineplot(data=df_melted, x='sigma', y='Spearman', hue='Metrique',
                     estimator='median', 
                     errorbar=lambda x: (x.quantile(0.25), x.quantile(0.75)),
                     marker="o")

        plt.title(f"Impact de {param} sur la structure (Taille {n_taille})")
        plt.xlabel(f"Écart-type de {param} (Sigma)")
        plt.ylabel("Corrélation de Spearman")
        plt.axhline(0, color='black', linestyle='--', alpha=0.3)
        plt.grid(True, alpha=0.3)
        
        # Sauvegarde
        plt.savefig(f"figures/graph_{param}_{n_taille}.png")
        plt.close()

if __name__ == "__main__":
    tracer_synthese_globale()