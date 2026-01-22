# 🚀 Guide de Démarrage Rapide

## Installation

Aucune installation supplémentaire n'est nécessaire ! Le projet utilise uniquement Python 3.7+

```bash
# Vérifiez votre version de Python
python --version  # ou python3 --version
```

## Lancement Rapide (Méthode Recommandée)

### Option 1 : Simulation Automatique Complète

La façon la plus simple de tester le système :

```bash
python simulation.py
```

Cette commande lance automatiquement :
- ✓ Le serveur central
- ✓ 4 parkings différents
- ✓ 5 voitures avec différents profils
- ✓ 4 scénarios de test

**Durée estimée :** 1-2 minutes

### Option 2 : Exemples Simples

Pour des démonstrations plus ciblées :

```bash
python exemple_simple.py
```

Puis choisissez :
1. Test simple (1 parking + 1 voiture)
2. Test multi-parkings (3 parkings + 1 voiture)

**Important :** Le serveur doit être lancé d'abord !

## Lancement Manuel (Mode Avancé)

Pour plus de contrôle, lancez chaque composant séparément :

### Étape 1 : Démarrer le Serveur

**Terminal 1 :**
```bash
python server.py
```

Vous devriez voir :
```
🚗 SERVEUR CENTRAL DE GESTION DE PARKINGS 🚗
Serveur démarré sur localhost:5000
En attente de connexions...
```

### Étape 2 : Créer des Parkings

**Terminal 2 (Python interactif) :**
```bash
python
```

Puis dans l'interpréteur Python :
```python
from parking import Parking

# Créer un parking
p1 = Parking(
    parking_id="P1",
    nom="Parking Centre",
    capacite_totale=50,
    prix_base_heure=3.0
)

# Connecter au serveur
p1.connect_to_server()
```

### Étape 3 : Créer des Voitures

**Terminal 3 (Python interactif) :**
```bash
python
```

Puis :
```python
from car import Car

# Créer une voiture
v1 = Car(
    car_id="V1",
    nom="Dupont",
    prenom="Jean",
    budget=15.0,
    duree_stationnement=3
)

# Connecter au serveur
v1.connect_to_server()

# Demander un parking
v1.request_parking(reservation=True)

# Attendre quelques secondes, puis évaluer les offres
import time
time.sleep(3)

best = v1.evaluate_offers()
print(f"Meilleure offre: {best}")

# Accepter l'offre
if best:
    v1.accept_offer(best['parking_id'])
```

## Scénarios de Test Disponibles

### 1. Réservation Simple
```python
from car import Car
car = Car("V1", "Test", "User", 20.0, 2)
car.connect_to_server()
car.request_parking(reservation=True)
time.sleep(3)
best = car.evaluate_offers()
car.accept_offer(best['parking_id'])
```

### 2. Négociation Active
```python
car.request_parking(reservation=True)
time.sleep(3)
best = car.evaluate_offers()

# Proposer 80% du prix
if best:
    proposed = best['price'] * 0.8
    car.negotiate_with_parking(best['parking_id'], proposed)
    time.sleep(2)
    
    # Réévaluer
    new_best = car.evaluate_offers()
    if new_best:
        car.accept_offer(new_best['parking_id'])
```

### 3. Recherche Multi-Parkings
```python
# Le système diffuse automatiquement à tous les parkings
car.request_parking(reservation=True)
time.sleep(3)

# Afficher toutes les offres
print(car.offers)

# Négocier avec plusieurs parkings
for parking_id, offer in car.offers.items():
    car.negotiate_with_parking(parking_id, offer['price'] * 0.85)
```

### 4. Annulation et Nouvelle Recherche
```python
car.request_parking(reservation=True)
time.sleep(3)

# Si pas satisfait
car.cancel_negotiation()

# Ajuster le budget
car.budget = 25.0

# Réessayer
car.request_parking(reservation=True)
```

## Commandes Utiles

### Vérifier l'état d'une voiture
```python
print(f"Budget: {car.budget}€")
print(f"Offres reçues: {len(car.offers)}")
print(f"Meilleure offre: {car.evaluate_offers()}")
```

### Vérifier l'état d'un parking
```python
print(f"Places disponibles: {parking.places_disponibles}/{parking.capacite_totale}")
print(f"Réservations actives: {len(parking.reservations)}")
```

### Voir les statistiques du serveur
Les statistiques s'affichent automatiquement toutes les 30 secondes dans le terminal du serveur.

## Génération de Rapports

Après une simulation, générez des rapports :

```python
from reports import ReportGenerator

reporter = ReportGenerator()

# Ajouter des données (fait automatiquement pendant la simulation)
# ...

# Générer tous les rapports
reporter.generate_all_reports()
```

Cela créera :
- `rapport_YYYYMMDD_HHMMSS.txt` : Rapport textuel détaillé
- `rapport_YYYYMMDD_HHMMSS.json` : Données JSON
- `negociations_YYYYMMDD_HHMMSS.csv` : Fichier CSV pour Excel

## Visualisations Graphiques (Optionnel)

Si vous installez matplotlib :

```bash
pip install matplotlib
```

Puis :
```python
from reports import ReportGenerator, create_visualizations

reporter = ReportGenerator()
# ... après simulation ...
create_visualizations(reporter)
```

Cela générera des graphiques :
- Évolution des réductions dans le temps
- Taux de réussite cumulé
- Distribution des réductions
- Proportion succès/échecs

## Configuration Personnalisée

Éditez `config.py` pour personnaliser :

```python
from config import *

# Modifier les seuils de négociation
NEGOTIATION_CONFIG['car']['accept_threshold'] = 0.7  # Accepter si prix <= 70% budget

# Modifier les multiplicateurs de prix
PRICE_MULTIPLIERS['occupation']['high']['multiplier'] = 1.5  # +50% si très occupé
```

## Résolution de Problèmes

### Erreur "Connection refused"
→ Le serveur n'est pas lancé. Lancez d'abord `python server.py`

### Erreur "Address already in use"
→ Le port 5000 est déjà utilisé. Arrêtez le serveur précédent ou changez le port dans `config.py`

### Aucune offre reçue
→ Vérifiez que les parkings sont connectés et ont des places disponibles

### Négociation rejetée
→ Le prix proposé est trop bas. Augmentez votre proposition ou votre budget

## Arrêt Propre

Pour arrêter proprement :

1. **Voitures et Parkings :**
   ```python
   car.disconnect()
   parking.disconnect()
   ```

2. **Serveur :**
   Appuyez sur `Ctrl+C` dans le terminal

3. **Simulation :**
   La simulation se termine automatiquement ou `Ctrl+C`

## Exemples Complets

### Exemple 1 : Test Complet Simple

```bash
# Terminal 1
python server.py

# Terminal 2
python exemple_simple.py
# Choisir option 1
```

### Exemple 2 : Simulation Multi-Scénarios

```bash
python simulation.py
```

### Exemple 3 : Mode Interactif

```bash
# Terminal 1
python server.py

# Terminal 2-3-4 : Créez vos propres parkings et voitures
# Voir section "Lancement Manuel"
```

## Prochaines Étapes

1. ✅ Tester les exemples simples
2. ✅ Lancer la simulation complète
3. ✅ Expérimenter avec différents profils
4. ✅ Générer des rapports
5. 🎯 Modifier les stratégies de négociation
6. 🎯 Créer vos propres scénarios
7. 🎯 Ajouter de nouvelles fonctionnalités

## Support

Pour toute question ou problème :
1. Consultez le README.md pour la documentation complète
2. Vérifiez les messages d'erreur dans les terminaux
3. Examinez les fichiers de rapports générés

---

**Bon test ! 🚗🅿️**
