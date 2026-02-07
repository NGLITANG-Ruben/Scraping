# Importation des bibliothèques nécessaires au fonctionnement de l'application
from flask import Flask, render_template, request, redirect, url_for, send_file, session, flash
# Flask : framework web pour créer l'application
# render_template : pour générer des pages HTML à partir de templates
# request : pour gérer les requêtes HTTP entrantes
# redirect : pour rediriger vers d'autres URLs
# url_for : pour générer des URLs vers les fonctions de l'application
# send_file : pour envoyer des fichiers en téléchargement
# session : pour gérer les sessions utilisateur
# flash : pour afficher des messages temporaires à l'utilisateur

import sqlite3  # Base de données SQLite pour stocker les informations
from datetime import datetime  # Pour manipuler les dates et heures
import requests  # Pour faire des requêtes HTTP vers des sites web
from bs4 import BeautifulSoup  # Pour parser et manipuler le HTML
from urllib.parse import urlparse  # Pour analyser et valider les URLs
import os  # Pour les opérations sur le système de fichiers
import json  # Pour manipuler des données au format JSON
import csv  # Pour générer des fichiers CSV
import openpyxl  # Pour générer des fichiers Excel
from io import StringIO, BytesIO  # Pour manipuler des données en mémoire comme des fichiers

# Initialisation de l'application Flask
app = Flask(__name__)
# Définition d'une clé secrète pour sécuriser les sessions
app.secret_key = '9cd97101ec0923553e1c86a3d2ab90f93d0516227d25748f365cbe0cbf62877c'

# Configuration de la base de données et du dossier de stockage
DATABASE = 'database.db'  # Nom du fichier de base de données
UPLOAD_FOLDER = 'scraped_files'  # Dossier où seront stockés les fichiers téléchargés
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER  # Configuration de Flask
# Création du dossier de téléchargement s'il n'existe pas
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Fonction pour établir une connexion à la base de données
def get_db_connection():
    conn = sqlite3.connect(DATABASE)  # Connexion à la base SQLite
    conn.row_factory = sqlite3.Row  # Retourne les résultats comme des dictionnaires
    return conn

# Fonction pour initialiser la base de données
def init_db():
    conn = sqlite3.connect(DATABASE)  # Connexion à la base
    cursor = conn.cursor()  # Création d'un curseur pour exécuter des commandes SQL
    
    # Création de la table principale si elle n'existe pas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Dashboard_table (
            id INTEGER PRIMARY KEY AUTOINCREMENT,   
            filename TEXT NOT NULL,   
            url TEXT NOT NULL,   
            timestamp TEXT NOT NULL,   
            status TEXT NOT NULL,  
            extracted_content TEXT,   
            step1_completed BOOLEAN DEFAULT 0,   
            step2_completed BOOLEAN DEFAULT 0,   
            step3_completed BOOLEAN DEFAULT 0,   
            step4_completed BOOLEAN DEFAULT 0  
        )
    ''')
    conn.commit()  # Validation des changements
    conn.close()  # Fermeture de la connexion

# Fonction pour mettre à jour le schéma de la base si nécessaire
def update_db_schema():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Récupération des informations sur les colonnes existantes
    cursor.execute("PRAGMA table_info(Dashboard_table)")
    columns = [column[1] for column in cursor.fetchall()]
    
    # Liste des colonnes à ajouter si elles n'existent pas
    columns_to_add = ['extracted_content', 'step1_completed', 'step2_completed', 'step3_completed', 'step4_completed']
    
    # Ajout des colonnes manquantes
    for column in columns_to_add:
        if column not in columns:
            try:
                if column == 'extracted_content':
                    # Ajout d'une colonne TEXT pour le contenu extrait
                    cursor.execute('ALTER TABLE Dashboard_table ADD COLUMN extracted_content TEXT')
                else:
                    # Ajout de colonnes BOOLEAN pour le suivi des étapes
                    cursor.execute(f'ALTER TABLE Dashboard_table ADD COLUMN {column} BOOLEAN DEFAULT 0')
                conn.commit()  # Validation des changements
            except sqlite3.Error as e:
                print(f"Erreur: {e}")  # Affichage des erreurs
    
    conn.close()  # Fermeture de la connexion

# Initialisation de la base de données au démarrage
init_db()
update_db_schema()  # Mise à jour du schéma si nécessaire

# Fonction pour valider si une URL est bien formée
def is_valid_url(url):
    try:
        result = urlparse(url)  # Découpage de l'URL en composants
        # Vérification que l'URL a un schéma (http/https) et un nom de domaine
        return all([result.scheme, result.netloc])
    except:
        return False  # Retourne False en cas d'erreur

# Fonction pour récupérer le contenu HTML d'une URL
def get_html_content(url):
    try:
        # Définition d'un en-tête User-Agent pour simuler un navigateur
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        # Requête HTTP GET vers l'URL
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()  # Vérification que la requête a réussi
        return response.text  # Retourne le contenu HTML
    except requests.RequestException as e:
        return None  # Retourne None en cas d'erreur

# Fonction pour trouver des éléments HTML par balise et classe
def find_elements_by_class(html_content, tag, class_name):
    try:
        # Parsing du HTML avec BeautifulSoup
        soup = BeautifulSoup(html_content, 'html.parser')
        # Recherche de tous les éléments correspondant à la balise et classe
        elements = soup.find_all(tag, class_=class_name)
        return elements  # Retourne la liste des éléments trouvés
    except Exception as e:
        return None  # Retourne None en cas d'erreur

# Fonction pour générer un fichier selon le format demandé
def generate_file(content, file_extension):
    if file_extension == '.csv':
        # Création d'un fichier CSV en mémoire
        output = StringIO()  # Flux de texte en mémoire
        writer = csv.writer(output)  # Writer CSV
        writer.writerow(['Extracted Content'])  # En-tête de colonne
        for item in content:
            writer.writerow([item])  # Écriture de chaque élément
        return BytesIO(output.getvalue().encode('utf-8'))  # Conversion en bytes
    
    elif file_extension == '.json':
        # Création d'un fichier JSON en mémoire
        return BytesIO(json.dumps(content, indent=2, ensure_ascii=False).encode('utf-8'))
    
    elif file_extension == '.xlsx':
        # Création d'un fichier Excel en mémoire
        wb = openpyxl.Workbook()  # Nouveau classeur
        ws = wb.active  # Feuille active
        ws.title = "Extracted Content"  # Nom de la feuille
        ws.append(['Extracted Content'])  # En-tête de colonne
        for item in content:
            ws.append([item])  # Ajout de chaque élément
        output = BytesIO()  # Flux binaire en mémoire
        wb.save(output)  # Sauvegarde du classeur
        output.seek(0)  # Retour au début du flux
        return output
    
    else:  # Format texte par défaut
        # Conversion de la liste en texte avec sauts de ligne
        content_str = '\n'.join(content) if isinstance(content, list) else content
        return BytesIO(content_str.encode('utf-8'))  # Conversion en bytes

# Route principale - Page d'accueil avec les formulaires de scraping
@app.route('/', methods=['GET', 'POST'])
def home():
    # Récupération de l'URL pré-remplie depuis les paramètres de requête
    prefill_url = request.args.get('url', '')
    
    # Initialisation des variables pour stocker les données et erreurs
    html_content = None  # Contenu HTML brut
    error = None  # Erreur étape 1
    html_content_container = None  # Contenu des conteneurs
    error_container = None  # Erreur étape 2
    extracted_content = []  # Contenu extrait final
    error_elements = None  # Erreur étape 3
    download_error = None  # Erreur étape 4
    task_id = session.get('current_task_id')  # ID de la tâche en cours depuis la session

    # Traitement des requêtes POST (soumission de formulaires)
    if request.method == 'POST':
        action = request.form.get('action')  # Action à effectuer

        # Étape 1: Récupération du HTML complet depuis une URL
        if action == 'get_html':
            url = request.form.get('url-input')  # URL saisie par l'utilisateur
            if not url or not is_valid_url(url):
                error = "URL invalide."  # Message d'erreur
            else:
                html_content = get_html_content(url)  # Récupération du HTML
                if not html_content:
                    error = "Erreur lors de la récupération du contenu HTML."
                else:
                    try:
                        # Parsing et formatage du HTML
                        soup = BeautifulSoup(html_content, 'html.parser')
                        html_content = soup.prettify()
                        
                        # Enregistrement dans la base de données
                        filename = "//"  # Nom par défaut pour les tâches incomplètes
                        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")  # Date/heure actuelle
                        conn = get_db_connection()
                        cursor = conn.cursor()
                        # Insertion de la nouvelle tâche avec statut "pending"
                        cursor.execute('''
                            INSERT INTO Dashboard_table (filename, url, timestamp, status, step1_completed)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (filename, url, now, 'pending', 1))
                        conn.commit()
                        task_id = cursor.lastrowid  # Récupération de l'ID généré
                        conn.close()
                        
                        # Stockage dans la session
                        session['current_task_id'] = task_id
                        session['extracted_content'] = []  # Initialisation du contenu extrait

                        # Affichage de la page avec les données
                        return render_template('index.html', 
                                             html_content=html_content, 
                                             url=url, 
                                             task_id=task_id,
                                             prefill_url=prefill_url)
                    except Exception as e:
                        error = f"Erreur: {e}"  # Message d'erreur détaillé

        # Étape 2: Extraction des conteneurs HTML spécifiques
        elif action == 'extract_containers':
            url = request.form.get('url-input', '')
            html_content = request.form.get('html_content', '')
            balise_container = request.form.get('balise_container')  # Balise HTML (div, section, etc.)
            classe_container = request.form.get('classe_container')  # Classe CSS
            task_id = request.form.get('task_id', session.get('current_task_id'))

            # Validations
            if not task_id:
                error_container = "Session expirée. Veuillez recommencer."
            elif not html_content:
                error_container = "Veuillez d'abord récupérer le code HTML."
            elif not balise_container or not classe_container:
                error_container = "Veuillez entrer une balise et une classe de conteneur."
            else:
                # Recherche des éléments correspondants
                elements = find_elements_by_class(html_content, balise_container, classe_container)
                if elements:
                    # Conversion des éléments en texte
                    html_content_container = '\n'.join(str(element) for element in elements)
                    
                    # Marquer l'étape 2 comme complétée dans la base
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute('UPDATE Dashboard_table SET step2_completed = 1 WHERE id = ?', (task_id,))
                    conn.commit()
                    conn.close()
                    
                    # Stockage dans la session pour les étapes suivantes
                    session['html_content_container'] = html_content_container
                else:
                    error_container = "Aucun conteneur trouvé."

        # Étape 3: Extraction des éléments textuels spécifiques
        elif action == 'extract_text_elements':
            html_content_container = request.form.get('html_content_container', session.get('html_content_container', ''))
            task_id = request.form.get('task_id', session.get('current_task_id'))
            
            # Validations
            if not task_id:
                error_elements = "Session expirée. Veuillez recommencer."
            elif not html_content_container:
                error_elements = "Veuillez d'abord extraire les conteneurs HTML."
            else:
                # Définition des paires balise/classe à extraire
                elements_to_extract = [
                    ('element_tag_one', 'element_class_one'),
                    ('element_tag_two', 'element_class_two'),
                    ('element_tag_three', 'element_class_three'),
                    ('element_tag_four', 'element_class_four'),
                    ('element_tag_five', 'element_class_five')
                ]
                
                try:
                    # Parsing du HTML des conteneurs
                    soup = BeautifulSoup(html_content_container, 'html.parser')
                    extracted_content = []  # Liste pour stocker le contenu extrait
                    
                    # Parcours de tous les sélecteurs définis
                    for tag_field, class_field in elements_to_extract:
                        tag = request.form.get(tag_field)  # Balise HTML
                        class_name = request.form.get(class_field)  # Classe CSS
                        
                        if tag and class_name:
                            # Recherche des éléments correspondants
                            elements = soup.find_all(tag, class_=class_name)
                            for element in elements:
                                # Extraction du texte et nettoyage
                                text = element.get_text(' ', strip=True)
                                if text:
                                    extracted_content.append(text)  # Ajout à la liste
                                else :
                                    extracted_content.append('//')
                    
                    # Stockage du contenu extrait dans la session et la base
                    session['extracted_content'] = extracted_content
                    
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute('''
                        UPDATE Dashboard_table 
                        SET extracted_content = ?, step3_completed = 1 
                        WHERE id = ?
                    ''', ('\n'.join(extracted_content), task_id))
                    conn.commit()
                    conn.close()
                                    
                    if not extracted_content:
                        error_elements = "Aucun texte trouvé."
                        
                except Exception as e:
                    error_elements = f"Erreur: {str(e)}"  # Message d'erreur détaillé

    # Rendu du template avec toutes les variables nécessaires
    return render_template('index.html',
                         html_content=html_content,
                         error=error,
                         html_content_container=html_content_container,
                         error_container=error_container,
                         extracted_content=extracted_content,
                         error_elements=error_elements,
                         download_error=download_error,
                         prefill_url=prefill_url,
                         task_id=task_id)

# Route pour afficher le tableau de bord
@app.route('/dashboard')
def dashboard():
    # Connexion à la base et récupération de toutes les tâches
    conn = get_db_connection()
    tasks = conn.execute('SELECT * FROM Dashboard_table ORDER BY id DESC').fetchall()
    conn.close()
    
    # Récupération de la date actuelle pour l'affichage
    date_heure = datetime.now()
    # Rendu du template de tableau de bord avec les données
    return render_template('dashboard.html', 
                           date=date_heure.day,
                           mois=date_heure.month,
                           annee=date_heure.year,
                           tasks=tasks)

# Route pour gérer le téléchargement du fichier final
@app.route('/download', methods=['POST'])
def download():
    try:
        # Récupération des données du formulaire
        filename = request.form.get('file_name', 'extracted_data')  # Nom du fichier
        file_extension = request.form.get('file_extension', '.txt')  # Extension/format
        task_id = request.form.get('task_id', session.get('current_task_id'))  # ID de la tâche
        
        # Validation de l'existence de la tâche
        if not task_id:
            return render_template('error.html', message="Tâche non trouvée. Veuillez recommencer le processus.")
        
        # Vérification si les 3 premières étapes sont complétées
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT step1_completed, step2_completed, step3_completed, extracted_content FROM Dashboard_table WHERE id = ?', (task_id,))
        task = cursor.fetchone()
        
        if not task:
            conn.close()
            return render_template('error.html', message="Tâche non trouvée.")
        
        # Vérification que toutes les étapes nécessaires sont complétées
        steps_completed = [task['step1_completed'], task['step2_completed'], task['step3_completed']]
        
        if not all(steps_completed):
            conn.close()
            # Affichage d'une page d'erreur avec option de continuation
            return render_template('error.html', 
                                 message="Veuillez compléter toutes les étapes de scraping avant de télécharger.",
                                 task_id=task_id)
        
        # Récupération du contenu extrait depuis la base
        if task['extracted_content']:
            extracted_content = task['extracted_content'].split('\n')
        else:
            extracted_content = ["Aucun contenu à télécharger"]
        
        # Construction du nom de fichier complet
        full_filename = f"{filename}{file_extension}"
        
        # Génération du fichier dans le format demandé
        file_data = generate_file(extracted_content, file_extension)
        
        # Mapping des types MIME pour les différents formats
        mimetypes = {
            '.csv': 'text/csv',
            '.json': 'application/json',
            '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            '.txt': 'text/plain'
        }
        
        # Chemin complet du fichier à sauvegarder
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], full_filename)
        
        # Sauvegarde du fichier sur le disque
        with open(filepath, 'wb') as f:
            f.write(file_data.getvalue())
        
        # Mise à jour de la base : marquage comme complété et enregistrement du nom de fichier
        cursor.execute('''
            UPDATE Dashboard_table 
            SET filename = ?, step4_completed = 1, status = 'completed'
            WHERE id = ?
        ''', (full_filename, task_id))
        conn.commit()
        conn.close()
        
        # Nettoyage de la session
        session.pop('extracted_content', None)
        session.pop('current_task_id', None)
        session.pop('html_content_container', None)
        
        # Envoi du fichier en téléchargement au navigateur
        return send_file(filepath, 
                        mimetype=mimetypes.get(file_extension, 'text/plain'), 
                        as_attachment=True, 
                        download_name=full_filename)
            
    except Exception as e:
        # Gestion des erreurs et nettoyage
        if 'conn' in locals():
            conn.close()
        # Affichage d'une page d'erreur
        return render_template('error.html', message=f"Erreur lors du téléchargement: {str(e)}")

# Route pour supprimer une tâche
@app.route('/delete/<int:task_id>')
def delete_task(task_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Récupération du nom de fichier pour suppression physique si nécessaire
    cursor.execute('SELECT filename FROM Dashboard_table WHERE id = ?', (task_id,))
    task = cursor.fetchone()

    # Suppression du fichier s'il existe et n'est pas le placeholder "//"
    if task and task['filename'] != "//":
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], task['filename'])
        if os.path.exists(filepath):
            os.remove(filepath)  # Suppression physique du fichier

    # Suppression de l'entrée dans la base de données
    cursor.execute('DELETE FROM Dashboard_table WHERE id = ?', (task_id,))
    conn.commit()
    conn.close()
    
    # Redirection vers le tableau de bord
    return redirect(url_for('dashboard'))

# Route pour visualiser le contenu d'un fichier scrapé
@app.route('/view/<int:task_id>')
def view_file(task_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Récupération des informations de la tâche
    cursor.execute('SELECT filename, status, extracted_content FROM Dashboard_table WHERE id = ?', (task_id,))
    task = cursor.fetchone()
    conn.close()

    # Validation que la tâche existe et est complétée
    if not task or task['status'] != 'completed':
        return "Fichier non trouvé ou scraping non terminé."

    # Récupération du contenu ou message par défaut
    file_content = task['extracted_content'] or "Aucun contenu extrait disponible."
    
    # Affichage du contenu dans un template dédié
    return render_template('view_file.html', file_content=file_content)

# Route pour continuer une tâche incomplète
@app.route('/continue/<int:task_id>')
def continue_scraping(task_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Récupération de l'URL et du contenu extrait existant
    cursor.execute('SELECT url, extracted_content FROM Dashboard_table WHERE id = ?', (task_id,))
    task = cursor.fetchone()
    conn.close()

    if not task:
        return "Tâche non trouvée."

    # Mise en session des informations pour reprendre le travail
    session['current_task_id'] = task_id
    if task['extracted_content']:
        session['extracted_content'] = task['extracted_content'].split('\n')
    
    # Redirection vers la page principale avec l'URL pré-remplie
    return redirect(url_for('home') + f'?url={task["url"]}')

# Point d'entrée de l'application
if __name__ == '__main__':
    # Lancement du serveur de développement Flask
    app.run(debug=True)  # debug=True pour le développement (à désactiver en production)