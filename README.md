# 📊 Scraping Tool – Collecte automatique de données

Outil destiné aux **data analysts** qui permet de récolter automatiquement des données depuis des sites web et de les structurer dans des fichiers exploitables (`.csv`, `.json`, `.xlsx`, `.xml`, `.txt`) afin d'effectuer des analyses.

Développé en **Python** avec le framework **Flask** et les technologies de scraping **Beautiful Soup**, **Requests** et **Pandas**.

---

## 🚀 Fonctionnalités

- **Vérification d'URL** : saisie de l'URL cible et affichage du code HTML de la page.
- **Extraction ciblée** : indication d'un conteneur (balise + classe) pour isoler les données à récupérer.
- **Sélection d'éléments** : récupération de plusieurs éléments internes (balise + classe), avec gestion des erreurs.
- **Aperçu des données** : affichage du texte extrait avant l'export.
- **Export multi-format** : sauvegarde des données en CSV, JSON, Excel, XML ou TXT.
- **Gestion des fichiers** : consultation des fichiers générés (dossier `scraped_files/`) via l'interface.
- **Pages dédiées** : tableau de bord, liste des fichiers, visualisation d'un fichier, contact et page d'erreur.

---

## 🛠️ Technologies utilisées

| Outil | Rôle |
|-------|------|
| [Flask](https://flask.palletsprojects.com/) | Framework web : routes et interface |
| [Requests](https://requests.readthedocs.io/) | Requêtes HTTP vers les sites cibles |
| [Beautiful Soup](https://www.crummy.com/software/BeautifulSoup/bs4/doc/) | Analyse du HTML et extraction des données |
| [Pandas](https://pandas.pydata.org/) | Structuration et export des données |
| HTML / CSS / JavaScript | Interface utilisateur |

---

## 📁 Structure du projet

```text
Scraping/
├── app.py                 # Application Flask (routes + logique de scraping)
├── requirements.txt       # Dépendances Python
├── .gitignore             # Fichiers ignorés par Git
├── scraped_files/         # Fichiers générés par le scraping (exemples inclus)
├── static/
│   ├── css/               # Feuilles de style (style, dashboard, contact, error, ...)
│   ├── img/               # Icônes et images
│   └── js/                # Scripts (script.js, entete.js, contact.js, error.js)
└── templates/
    ├── index.html         # Page principale de scraping
    ├── dashboard.html     # Tableau de bord
    ├── all.html           # Liste des fichiers
    ├── view_file.html     # Visualisation d'un fichier
    ├── contact.html       # Page de contact
    └── error.html         # Page d'erreur
```

---

## ⚙️ Installation et lancement

### 1. Cloner le dépôt

```bash
git clone https://github.com/NGLITANG-Ruben/Scraping.git
cd Scraping
```

### 2. Créer un environnement virtuel (recommandé)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Lancer l'application

```bash
python app.py
```

### 5. Ouvrir l'interface

Rendez-vous sur **http://127.0.0.1:5000** dans votre navigateur.

---

## 📝 Utilisation

1. **Saisissez l'URL** du site cible et validez : le code HTML de la page s'affiche.
2. **Indiquez la balise et la classe du conteneur** qui regroupe les informations à extraire.
3. **Renseignez les éléments** à récupérer (balise + classe pour chaque donnée) et validez : le texte extrait s'affiche.
4. **Choisissez le nom et le format du fichier** (CSV, JSON, XLSX, XML, TXT) puis lancez le scraping : le fichier est enregistré dans `scraped_files/`.

---

## ⚠️ Usage responsable

Respectez les conditions d'utilisation des sites ciblés, leur fichier `robots.txt` et la législation en vigueur sur la protection des données avant tout scraping.

---

## 🤝 Contribution

Les contributions sont les bienvenues :

1. Forkez le projet
2. Créez une branche : `git checkout -b feature/amelioration`
3. Commitez : `git commit -m "Ajout d'une fonctionnalité"`
4. Poussez : `git push origin feature/amelioration`
5. Ouvrez une Pull Request

---

## 📧 Contact

**NGLITANG Ruben** – [GitHub](https://github.com/NGLITANG-Ruben)

Pour toute question ou suggestion, ouvrez une *issue*.

---

⭐ Si ce projet vous est utile, n'hésitez pas à lui donner une étoile !
