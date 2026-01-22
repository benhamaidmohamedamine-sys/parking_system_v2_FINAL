# Protocole de Negociation - Comment ca marche ?

## Vue d'ensemble

Le systeme permet a des voitures de trouver et negocier une place de parking au meilleur prix.

```
   VOITURE                    SERVEUR                    PARKING
      |                          |                          |
      |  "Je cherche une place"  |                          |
      |------------------------->|                          |
      |                          |  "Une voiture cherche"   |
      |                          |------------------------->|
      |                          |                          |
      |                          |     "Voici mon prix"     |
      |    "Offre: 15 EUR"       |<-------------------------|
      |<-------------------------|                          |
      |                          |                          |
```

---

## Les 4 etapes de la negociation

### Etape 1 : La demande
La voiture envoie une demande avec :
- Son budget maximum
- La duree de stationnement souhaitee

### Etape 2 : Les offres
Tous les parkings disponibles repondent avec leur prix.
Le prix varie selon :
- Le taux d'occupation (plus c'est plein, plus c'est cher)
- Le jour de la semaine (weekend = +20%)

### Etape 3 : La negociation
Si le prix est trop eleve, la voiture peut negocier :

```
Voiture : "Je propose 10 EUR"
    |
    v
Parking : "Non, mais je peux faire 13 EUR" (contre-offre)
    |
    v
Voiture : "OK pour 12 EUR ?" (contre-contre-offre)
    |
    v
Parking : "D'accord, 12 EUR - PRIX FINAL"
```

Le parking ne descend jamais en dessous de -15% de son prix initial.

### Etape 4 : La reservation
Une fois le prix accepte, la place est reservee et le parking met a jour ses places disponibles.

---

## Regles simples

| Situation | Action |
|-----------|--------|
| Prix < 70% du budget | Acceptation immediate |
| Prix dans le budget | Negociation pour economiser |
| Prix > budget | Negociation agressive |
| Echec negociation | Essai avec un autre parking |

---

## Exemple concret

**Situation** : Marie cherche une place pour 3h, budget 15 EUR

1. Marie envoie sa demande
2. 3 parkings repondent :
   - Parking A : 18 EUR
   - Parking B : 14 EUR
   - Parking C : 12 EUR
3. Marie choisit Parking C (meilleur prix)
4. Prix dans le budget -> elle accepte directement
5. Reservation confirmee !

---

## Schema resume

```
[VOITURE]                                           [PARKING]
    |                                                   |
    |  1. Demande de place                              |
    |-------------------------------------------------->|
    |                                                   |
    |  2. Offre de prix                                 |
    |<--------------------------------------------------|
    |                                                   |
    |  3. Negociation (si necessaire)                   |
    |<------------------------------------------------->|
    |                                                   |
    |  4. Acceptation + Reservation                     |
    |-------------------------------------------------->|
    |                                                   |
    |  5. Confirmation                                  |
    |<--------------------------------------------------|
```

C'est tout ! Le systeme gere automatiquement toutes ces etapes.
