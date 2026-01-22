# 🚗 Système de Gestion Intelligente de Parkings

Projet de recherche M1 - Gestion distribuée de parkings avec négociation en temps réel

## 📋 Description

Ce projet implémente un système distribué permettant à des véhicules intelligents de communiquer avec plusieurs parkings connectés pour négocier dynamiquement une place et un tarif. Le système utilise une architecture client-serveur avec sockets TCP/IP.

### Caractéristiques principales

- **Architecture distribuée** : Serveur central + clients (parkings et voitures)
- **Négociation multi-parkings** : Une voiture peut négocier simultanément avec plusieurs parkings
- **Prix dynamiques** : Tarifs ajustés selon l'occupation, le jour, et le profil client
- **Deux scénarios** : Réservation à l'avance ou recherche en temps réel
- **Système de fidélité** : Réductions pour clients réguliers

## 🏗️ Architecture

```
┌─────────────────┐
│  Serveur Central│
│   (port 5000)   │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
┌───▼──┐  ┌──▼───┐
│Parkings│  │Voitures│
│  P1-P4  │  │  V1-V5  │
└────────┘  └────────┘
```

### Composants

1. **Server (server.py)** : Serveur central qui gère toutes les communications et négociations
2. **Parking (parking.py)** : Entité parking avec tarification dynamique
3. **Car (car.py)** : Entité voiture avec profil utilisateur et stratégie de négociation
4. **Simulation (simulation.py)** : Scénarios de test

## 🚀 Installation et Exécution

### Prérequis

- Python 3.7+
- Aucune dépendance externe (utilise uniquement la bibliothèque standard)

### Lancement rapide

#### Option 1 : Simulation complète (recommandé)

```bash
python simulation.py
```

Cette commande lance automatiquement :
- Le serveur central
- 4 parkings avec différentes capacités
- 5 voitures avec différents profils
- Plusieurs scénarios de test

#### Option 2 : Lancement manuel

**Terminal 1 - Serveur :**
```bash
python server.py
```

**Terminal 2 - Parkings :**
```python
from parking import Parking
p1 = Parking("P1", "Centre-Ville", 50, 3.5)
p1.connect_to_server()
```

**Terminal 3 - Voitures :**
```python
from car import Car
v1 = Car("V1", "Dupont", "Jean", 15.0, 3)
v1.connect_to_server()
v1.request_parking(reservation=True)
```

## 📊 Profils et Données

### Profil Parking

- **ID** : Identifiant unique
- **Nom** : Nom du parking
- **Capacité** : Nombre total de places
- **Prix de base/heure** : Tarif de référence
- **Réduction fidélité** : % de réduction pour clients fidèles
- **Localisation** : Zone géographique

### Profil Voiture

- **ID** : Identifiant unique
- **Nom/Prénom** : Identité du conducteur
- **Budget** : Budget maximum
- **Durée** : Durée prévue de stationnement
- **Préférences** : Age, type de sortie, priorités

## 🔄 Flux de Communication

### 1. Réservation à l'avance

```
Voiture → Serveur : REQUEST_PARKING (reservation=True)
Serveur → Parkings : REQUEST_OFFER (diffusion)
Parkings → Serveur → Voiture : OFFER (prix, disponibilité)
Voiture → Serveur → Parking : NEGOTIATE (prix proposé)
Parking → Serveur → Voiture : COUNTER_OFFER (nouveau prix)
Voiture → Serveur → Parking : ACCEPT_OFFER
Parking → Serveur → Voiture : RESERVATION_CONFIRMED
```

### 2. Temps réel

```
Voiture → Serveur : REQUEST_PARKING (reservation=False)
Serveur → Parkings : REQUEST_OFFER
Parkings → Serveur → Voiture : OFFER
Voiture → Serveur → Parking : ACCEPT_OFFER (meilleur prix)
Parking → Serveur → Voiture : RESERVATION_CONFIRMED
```

## 💰 Tarification Dynamique

Le prix final est calculé selon :

```python
Prix = Prix_base_heure × Durée × Multiplicateurs

Multiplicateurs :
- Taux d'occupation > 80% : ×1.3
- Taux d'occupation > 60% : ×1.15
- Taux d'occupation < 30% : ×0.9
- Weekend : ×1.2
- Vendredi : ×1.1
- Client fidèle : ×(1 - réduction)
- Variation aléatoire : ×(0.95 à 1.05)
```

## 🎯 Scénarios de Test

### Scénario 1 : Réservation avec négociation
- 3 voitures demandent simultanément
- Négociation automatique basée sur le budget
- Acceptation de la meilleure offre

### Scénario 2 : Temps réel
- Recherche immédiate sans négociation
- Acceptation rapide du meilleur prix

### Scénario 3 : Négociation complexe
- Voiture avec budget très limité
- Plusieurs tentatives de négociation
- Annulation et nouvelle recherche si échec

### Scénario 4 : Compétition
- 5 voitures pour 3 places disponibles
- Course à l'acceptation
- Gestion de l'échec pour les perdants

## 🎮 Stratégies de Négociation

### Stratégie Voiture

```python
if prix <= budget × 0.8:
    accepter_immédiatement()
elif prix <= budget × 1.1:
    proposer(prix × 0.85)
    attendre_contre_offre()
    if nouvelle_offre <= budget:
        accepter()
else:
    annuler_et_recommencer()
```

### Stratégie Parking

```python
prix_min = prix_calcul × 0.9

if proposition >= prix_min:
    contre_offre = (proposition + prix_calcul) / 2
    accepter_avec_contre_offre()
else:
    rejeter()
```

## 📈 Statistiques Affichées

Le serveur affiche périodiquement :
- Nombre de parkings/voitures connectés
- Places totales et disponibles
- Négociations actives
- Taux de réussite des réservations
- Revenu total généré

## 🛠️ Fonctionnalités Avancées

### Multi-threading
- Chaque connexion gérée dans un thread séparé
- Communication asynchrone
- Pas de blocage des opérations

### Gestion des erreurs
- Reconnexion automatique
- Timeouts sur les négociations
- Validation des messages

### Extensibilité
- Ajout facile de nouveaux critères de décision
- Nouvelles stratégies de négociation
- Intégration de nouveaux types d'entités

## 📝 Protocole de Messages

### Types de messages

**Voiture → Serveur :**
- `REGISTER_CAR` : Enregistrement
- `REQUEST_PARKING` : Demande de parking
- `NEGOTIATE` : Proposition de prix
- `ACCEPT_OFFER` : Acceptation
- `CANCEL_NEGOTIATION` : Annulation

**Parking → Serveur :**
- `REGISTER_PARKING` : Enregistrement
- `SEND_OFFER` : Envoi d'offre
- `SEND_COUNTER_OFFER` : Contre-proposition
- `REJECT_NEGOTIATION` : Rejet
- `CONFIRM_RESERVATION` : Confirmation

**Serveur → Tous :**
- Redistribution des messages aux destinataires appropriés

## 🔍 Tests et Validation

### Tests unitaires (à implémenter)
```bash
python -m pytest tests/
```

### Tests de charge
- Simuler 100+ voitures simultanées
- Vérifier la stabilité du serveur
- Mesurer les temps de réponse

## 📚 Améliorations Futures

1. **Interface graphique**
   - Visualisation en temps réel
   - Carte des parkings
   - Tableau de bord statistiques

2. **Intelligence artificielle**
   - Apprentissage des préférences utilisateur
   - Prédiction des pics d'affluence
   - Optimisation des prix

3. **Réseau réel**
   - Déploiement sur serveur distant
   - Communication sécurisée (SSL/TLS)
   - API REST

4. **Bases de données**
   - Persistance des réservations
   - Historique des transactions
   - Profils utilisateurs

5. **Mobile**
   - Application mobile
   - Notifications push
   - Géolocalisation

## 👥 Auteurs

- **LABINSKY Charlélie** - p2205669
- **BENHAMAID Mohamed Amine** - p2512882

**Encadrant :** M. AKINE Samir

## 📄 License

Projet académique - M1 Informatique

---

**Date :** Janvier 2026  
**Université :** [À compléter]  
**Module :** M1if11 - Ouverture à la Recherche
