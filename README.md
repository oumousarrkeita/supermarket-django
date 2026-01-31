#  Gestion de supermarché – Django
## Description Ce projet est une application web développée avec **Django** pour la gestion de supermarché. 

Elle permet :
- Gestion des produits 
- Suivi des stocks via les mouvements de stock 
- Enregistrement des ventes 
- Tableau de bord avec indicateurs clés 
- Interface chatbot développée avec **CrewAI** 

## Technologies 
- Python 3.11 
- Django 
- SQLite 
- Bootstrap 5 
- CrewAI (mode local, sans dépendance à une API externe) 

## Chatbot 
Le chatbot est intégré à l'interface utilisateur du tableau de bord. 
Il est implémenté à l'aide des agents et outils **CrewAI**, connectés à la base de données. 

L'architecture est conçue pour une intégration LLM, mais fonctionne actuellement en **mode déterministe local** pour une stabilité et une utilisation hors ligne optimales. 

## Installation 
```bash
 python -m venv .venv source .venv/bin/activate # Windows : .venv\Scripts\activate pip install -r requirements.txt python manage.py migrate python manage.py runserver