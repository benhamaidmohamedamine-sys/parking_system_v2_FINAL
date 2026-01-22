"""
Fichier de configuration du système de gestion de parkings
"""

# Configuration du serveur
SERVER_CONFIG = {
    'host': 'localhost',
    'port': 5000,
    'max_connections': 100,
    'stats_display_interval': 30,  # secondes
}

# Configuration des parkings par défaut
DEFAULT_PARKING_CONFIG = {
    'reduction_fidele_min': 0.05,
    'reduction_fidele_max': 0.20,
    'prix_min_heure': 1.0,
    'prix_max_heure': 8.0,
    'capacite_min': 20,
    'capacite_max': 200,
}

# Multiplicateurs de prix dynamiques
PRICE_MULTIPLIERS = {
    'occupation': {
        'high': {'threshold': 0.8, 'multiplier': 1.3},    # > 80% occupé
        'medium': {'threshold': 0.6, 'multiplier': 1.15}, # > 60% occupé
        'low': {'threshold': 0.3, 'multiplier': 0.9},     # < 30% occupé
    },
    'jour_semaine': {
        'weekend': 1.2,    # Samedi & Dimanche
        'vendredi': 1.1,   # Vendredi
        'normal': 1.0,     # Lundi-Jeudi
    },
    'variation_aleatoire': {
        'min': 0.95,
        'max': 1.05,
    }
}

# Configuration de négociation
NEGOTIATION_CONFIG = {
    'car': {
        'accept_threshold': 0.8,      # Accepter si prix <= 80% budget
        'negotiate_threshold': 1.1,    # Négocier si prix <= 110% budget
        'initial_offer': 0.85,         # Proposer 85% du prix
        'min_offer': 0.6,              # Ne pas descendre sous 60% du budget
    },
    'parking': {
        'min_acceptable': 0.9,         # Accepter si >= 90% du prix calculé
        'counter_offer_strategy': 'middle',  # 'middle', 'high', 'low'
    },
    'timeout': {
        'offer_wait': 3,               # Secondes pour attendre les offres
        'negotiation_round': 2,        # Secondes par round de négociation
        'max_rounds': 3,               # Nombre max de rounds
    }
}

# Profils de voitures prédéfinis
CAR_PROFILES = {
    'etudiant': {
        'budget_range': (5.0, 15.0),
        'duree_range': (2, 6),
        'priorite': 'prix',
        'reduction_eligible': True,
    },
    'travailleur': {
        'budget_range': (15.0, 30.0),
        'duree_range': (4, 9),
        'priorite': 'proximite',
        'reduction_eligible': True,
    },
    'visiteur': {
        'budget_range': (10.0, 25.0),
        'duree_range': (1, 4),
        'priorite': 'disponibilite',
        'reduction_eligible': False,
    },
    'premium': {
        'budget_range': (30.0, 60.0),
        'duree_range': (1, 12),
        'priorite': 'rapidite',
        'reduction_eligible': True,
    }
}

# Types de parkings prédéfinis
PARKING_TYPES = {
    'centre_ville': {
        'prix_base_range': (4.0, 6.0),
        'capacite_range': (30, 80),
        'reduction_fidele': 0.15,
    },
    'gare': {
        'prix_base_range': (2.5, 4.0),
        'capacite_range': (80, 150),
        'reduction_fidele': 0.10,
    },
    'universite': {
        'prix_base_range': (1.5, 3.0),
        'capacite_range': (50, 120),
        'reduction_fidele': 0.20,
    },
    'commercial': {
        'prix_base_range': (2.0, 4.5),
        'capacite_range': (100, 200),
        'reduction_fidele': 0.12,
    },
    'aeroport': {
        'prix_base_range': (5.0, 8.0),
        'capacite_range': (200, 500),
        'reduction_fidele': 0.08,
    }
}

# Scénarios de simulation
SIMULATION_SCENARIOS = {
    'scenario_1': {
        'nom': 'Réservation avec négociation',
        'nb_cars': 3,
        'nb_parkings': 4,
        'reservation': True,
        'auto_negotiate': True,
    },
    'scenario_2': {
        'nom': 'Temps réel',
        'nb_cars': 2,
        'nb_parkings': 4,
        'reservation': False,
        'auto_negotiate': False,
    },
    'scenario_3': {
        'nom': 'Forte demande',
        'nb_cars': 10,
        'nb_parkings': 3,
        'reservation': True,
        'auto_negotiate': True,
    },
    'scenario_4': {
        'nom': 'Compétition',
        'nb_cars': 5,
        'nb_parkings': 1,
        'reservation': False,
        'auto_negotiate': False,
    }
}

# Logging
LOGGING_CONFIG = {
    'level': 'INFO',  # DEBUG, INFO, WARNING, ERROR
    'format': '[%(levelname)s] %(message)s',
    'save_to_file': False,
    'log_file': 'parking_system.log',
}

# Statistiques
STATS_CONFIG = {
    'track_negotiations': True,
    'track_revenue': True,
    'track_occupancy': True,
    'track_success_rate': True,
    'export_to_csv': False,
    'csv_file': 'stats.csv',
}

# Messages d'aide
HELP_MESSAGES = {
    'server': """
    SERVEUR CENTRAL - Commandes disponibles :
    - stats : Afficher les statistiques
    - list : Lister les clients connectés
    - help : Afficher cette aide
    - quit : Arrêter le serveur
    """,
    
    'car': """
    VOITURE - Commandes disponibles :
    - request : Demander un parking
    - offers : Voir les offres reçues
    - negotiate <parking_id> <prix> : Négocier avec un parking
    - accept <parking_id> : Accepter une offre
    - cancel : Annuler la négociation
    - help : Afficher cette aide
    """,
    
    'parking': """
    PARKING - Commandes disponibles :
    - status : Afficher le statut
    - reservations : Lister les réservations
    - help : Afficher cette aide
    """
}

# Codes couleurs pour affichage terminal (optionnel)
COLORS = {
    'HEADER': '\033[95m',
    'OKBLUE': '\033[94m',
    'OKCYAN': '\033[96m',
    'OKGREEN': '\033[92m',
    'WARNING': '\033[93m',
    'FAIL': '\033[91m',
    'ENDC': '\033[0m',
    'BOLD': '\033[1m',
    'UNDERLINE': '\033[4m',
}

def get_config(section, key=None):
    """
    Récupère une valeur de configuration
    
    Args:
        section: Section de configuration
        key: Clé spécifique (optionnel)
    
    Returns:
        Configuration demandée
    """
    configs = {
        'server': SERVER_CONFIG,
        'parking': DEFAULT_PARKING_CONFIG,
        'car': NEGOTIATION_CONFIG['car'],
        'negotiation': NEGOTIATION_CONFIG,
        'price': PRICE_MULTIPLIERS,
        'profiles': CAR_PROFILES,
        'parking_types': PARKING_TYPES,
        'scenarios': SIMULATION_SCENARIOS,
        'logging': LOGGING_CONFIG,
        'stats': STATS_CONFIG,
    }
    
    if section not in configs:
        return None
    
    if key is None:
        return configs[section]
    
    return configs[section].get(key)

def print_colored(message, color='ENDC'):
    """Affiche un message en couleur (si supporté)"""
    if color in COLORS:
        print(f"{COLORS[color]}{message}{COLORS['ENDC']}")
    else:
        print(message)
