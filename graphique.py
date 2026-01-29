import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
import glob

def generer_tous_les_graphiques():
    # Dossier source et dossier destination
    dossier_source = "all_csv"
    dossier_figures = "figures"

    if not os.path.exists(dossier_figures):
        os.makedirs(dossier_figures)
        print(f"Répertoire '{dossier_figures}' créé.")

    # Vérifier si le dossier source existe
    if not os.path.exists(dossier_source):
        print(f"Erreur : Le dossier source '{dossier_source}' n'existe pas.")
        return

    # Cherche tous les fichiers CSV commençant par 'pos_' dans le dossier all_csv
    search_path = os.path.join(dossier_source, "pos_*.csv")
    fichiers_csv = glob.glob(search_path)

    if not fichiers_csv:
        print(f"Aucun fichier 'pos_*.csv' trouvé dans le dossier '{dossier_source}'.")
        return

    for chemin_fichier in fichiers_csv:
        nom_fichier = os.path.basename(chemin_fichier)
        print(f"Traitement de {nom_fichier}...")

        try:
            df = pd.read_csv(chemin_fichier)
            if df.empty or len(df) < 2:
                print(f"Fichier {nom_fichier} ignoré (trop peu de données).")
                continue
            
            # Identification dynamique de la colonne du paramètre
            colonnes = df.columns.tolist()
            if "position_num" not in colonnes:
                print(f"Format invalide dans {nom_fichier} ('position_num' manquant)")
                continue
            
            # On prend la première colonne qui n'est pas 'position_num'
            autres_colonnes = [c for c in colonnes if c != "position_num"]
            if not autres_colonnes:
                continue
            
            param_colonne = autres_colonnes[0]

            # Calcul du Rho (négatif car petit rang = grande vitesse/valeur)
            rho = -df['position_num'].corr(df[param_colonne])

            # Création du graphique
            plt.figure(figsize=(10, 6))
            plt.scatter(df['position_num'], df[param_colonne], alpha=0.5, color='#3498db')

            # Ligne de tendance
            # On ignore les NaN pour le polyfit au cas où
            mask = ~np.isnan(df['position_num']) & ~np.isnan(df[param_colonne])
            z = np.polyfit(df['position_num'][mask], df[param_colonne][mask], 1)
            p = np.poly1d(z)
            plt.plot(df['position_num'], p(df['position_num']), "r--", label=f"Tendance (ρ={rho:.3f})")

            # Affichage du Rho
            plt.text(0.95, 0.95, f'ρ = {rho:.3f}', 
                     transform=plt.gca().transAxes, fontsize=14, fontweight='bold',
                     va='top', ha='right', bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

            plt.title(f"Analyse : {param_colonne} vs Position\nSource : {nom_fichier}")
            plt.xlabel("Rang de position (0 = Avant)")
            plt.ylabel(f"Valeur de {param_colonne}")
            plt.grid(True, linestyle=':', alpha=0.6)

            # Sauvegarde dans le dossier figures
            save_name = nom_fichier.replace(".csv", ".png")
            plt.savefig(os.path.join(dossier_figures, save_name), dpi=300, bbox_inches='tight')
            plt.close()
            
            print(f"Graphique généré : {save_name} (ρ: {rho:.3f})")

        except Exception as e:
            print(f"Erreur sur {nom_fichier} : {e}")

if __name__ == "__main__":
    generer_tous_les_graphiques()