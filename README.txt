SMART FAV BRACELET — prototype Web App

CONTENU
- app.py : application Streamlit
- requirements.txt : dépendances Python

LANCEMENT LOCAL (ordinateur)
1. Installer Python 3.10 ou plus récent.
2. Ouvrir un terminal dans ce dossier.
3. Installer les dépendances :
   pip install -r requirements.txt
4. Démarrer l'application :
   streamlit run app.py
5. Ouvrir l'adresse locale affichée par Streamlit dans le navigateur.

PUBLICATION EN LIGNE
Le dossier peut être placé dans un dépôt GitHub privé ou public, puis déployé via Streamlit Community Cloud. Le déploiement public ne doit pas recevoir de données personnelles ou médicales réelles.

IMPORTANT
Cette version est un prototype pédagogique. Bluetooth, batterie, pouls et température sont simulés. L'état FAV est choisi manuellement. Aucune mesure ni aucun diagnostic n'est fourni par un bracelet réel. Une intégration matérielle BLE et une validation technique/clinique seront nécessaires avant tout usage réel.
