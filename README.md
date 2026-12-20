# 🛡️ PhishGuard : détection de sites de phishing

Projet **Advanced Machine Learning**  · Projet Démarche **CRISP-DM**

Peut-on détecter un site de phishing à partir de caractéristiques techniques, regrouper les attaques en familles et classer les sites à bloquer en priorité ? Ce dépôt contient les notebooks, le rapport et une application Streamlit .

## Résultats principaux

| Élément | Résultat |
| --- | --- |
| Jeu de données | PhiUSIIL : 235 795 sites, 235 370 après suppression des doublons |
| Modèle retenu | Régression logistique (rapide, explicable, donne un score de risque) |
| Test (modèle complet) | 7 phishing ratés sur 14 947, 0 site légitime bloqué sur 20 299 |
| Robustesse | F1 de 0,999 sans les 7 variables les plus « faciles » |
| Familles (Volet B) | Une petite famille de 356 sites aux adresses très obfusquées |
| Modèle « adresse seule » | Rappel de 0,993 sur le test, mais faux positifs sur certains sites connus |



## Structure du dépôt

```
.
├── 01_Comprehension_et_Preparation.ipynb     # CRISP-DM 1, 2, 3 : métier, EDA, préparation
├── 02_Volet_A_Modelisation_Evaluation.ipynb  # KNN, SVM, régression logistique
├── 03_Volet_B_Regroupement.ipynb             # K-Means, CAH, DBSCAN
├── 04_Evaluation_Score_de_risque.ipynb       # score en %, seuils, coût, calibration
├── 05_Deploiement_Application.ipynb          # modèle « adresse seule », base des sites
├── app.py                                    # application Streamlit
├── extraction_simple.py                      # extraction des caractéristiques d'une adresse
├── curseur_cyber.py                          # curseur animé de l'application
├── requirements.txt
├── Rapport_Projet_Phishing_CRISP-DM.pdf      # rapport (15 à 25 pages)
└── modeles/                                  # créé par les notebooks (voir plus bas)
```

## Installation

Python 3.10 ou plus récent est recommandé.

```bash
git clone <URL_DU_DEPOT>
cd <NOM_DU_DEPOT>
python -m venv .venv
# Windows : .venv\Scripts\activate      Linux / macOS : source .venv/bin/activate
pip install -r requirements.txt
```

## Données

Le jeu de données **n'est pas inclus** dans ce dépôt. Téléchargez-le depuis l'UCI Machine Learning Repository :

https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset

Placez le fichier `PhiUSIIL_Phishing_URL_Dataset.csv` à l'endroit indiqué dans le notebook 01 (dossier du projet ou Google Drive si vous utilisez Colab).

## Exécution des notebooks

Les notebooks sont conçus pour **Google Colab** (ou Jupyter). Exécutez-les **dans l'ordre**, de bout en bout :

1. `01` : prépare les données et crée le dossier `donnees/` (`train.csv`, `val.csv`, `test.csv`, `preparation.joblib`)
2. `02` : entraîne et évalue les modèles, crée `modeles/regression_logistique.joblib`
3. `03` : regroupe les sites de phishing, crée `modeles/familles.joblib`
4. `04` : score de risque en %, crée `modeles/reglages.json`
5. `05` : crée `modeles/modele_url.joblib` et `modeles/base_sites.csv.gz`

## Lancer l'application

Après avoir exécuté les notebooks, vérifiez que le dossier `modeles/` (avec `modele_url.joblib`, `base_sites.csv.gz` et `reglages.json`) est à côté de `app.py`, puis :

```bash
streamlit run app.py
```


## Données et licence

- **Jeu de données :** PhiUSIIL Phishing URL Dataset, Prasad et Chandra (2023), *Computers & Security*, 103545, doi : 10.1016/j.cose.2023.103545. UCI, identifiant 967.
- **Licence indiquée :** Creative Commons Attribution 4.0 (CC BY 4.0), à vérifier sur la page du jeu de données.
- **Modifications apportées :** suppression des doublons, transformation logarithmique, normalisation, découpage en apprentissage / validation / test par domaine.
- **Curseur animé :** Sweezy Cursors, https://sweezy-cursors.com/ (crédit obligatoire).


