import time
import threading
from car import Car
from parking import Parking
from server import CentralServer

def start_server():
    """Démarre le serveur dans un thread séparé"""
    server = CentralServer()
    server_thread = threading.Thread(target=server.start)
    server_thread.daemon = True
    server_thread.start()
    return server

def create_parkings():
    """Crée et connecte plusieurs parkings"""
    parkings = [
        Parking(
            parking_id="P1",
            nom="Parking Centre-Ville",
            capacite_totale=50,
            prix_base_heure=3.5,
            reduction_fidele=0.15,
            localisation={'zone': 'Centre', 'distance_km': 0.5}
        ),
        Parking(
            parking_id="P2",
            nom="Parking Gare",
            capacite_totale=100,
            prix_base_heure=2.8,
            reduction_fidele=0.10,
            localisation={'zone': 'Gare', 'distance_km': 1.2}
        ),
        Parking(
            parking_id="P3",
            nom="Parking Université",
            capacite_totale=75,
            prix_base_heure=2.0,
            reduction_fidele=0.20,
            localisation={'zone': 'Université', 'distance_km': 2.0}
        ),
        Parking(
            parking_id="P4",
            nom="Parking Shopping",
            capacite_totale=150,
            prix_base_heure=3.0,
            reduction_fidele=0.12,
            localisation={'zone': 'Commercial', 'distance_km': 1.5}
        ),
    ]
    
    # Connexion des parkings au serveur
    time.sleep(1)  # Attendre que le serveur soit pret
    for parking in parkings:
        if parking.connect_to_server():
            print(f"[OK] {parking.nom} connecte")
        time.sleep(0.3)
    
    return parkings

def create_cars():
    """Cree et connecte plusieurs voitures avec differents profils de vie reelle"""
    cars = [
        # --- PROFILS ETUDIANTS ---
        Car(
            car_id="V1",
            nom="Lefevre",
            prenom="Emma",
            budget=8.0,
            duree_stationnement=6,
            preferences={'age': 21, 'type_sortie': 'universite', 'priorite': 'prix', 
                        'description': 'Etudiante en medecine, cours toute la journee'}
        ),
        Car(
            car_id="V2",
            nom="Nguyen",
            prenom="Kevin",
            budget=6.0,
            duree_stationnement=4,
            preferences={'age': 19, 'type_sortie': 'universite', 'priorite': 'prix',
                        'description': 'Etudiant en informatique, budget tres limite'}
        ),
        
        # --- PROFILS TRAVAILLEURS ---
        Car(
            car_id="V3",
            nom="Dubois",
            prenom="Philippe",
            budget=25.0,
            duree_stationnement=9,
            preferences={'age': 45, 'type_sortie': 'travail_bureau', 'priorite': 'proximite',
                        'description': 'Cadre superieur, bureau en centre-ville'}
        ),
        Car(
            car_id="V4",
            nom="Martinez",
            prenom="Isabelle",
            budget=18.0,
            duree_stationnement=8,
            preferences={'age': 38, 'type_sortie': 'travail_bureau', 'priorite': 'prix',
                        'description': 'Comptable, stationnement quotidien'}
        ),
        Car(
            car_id="V5",
            nom="Moreau",
            prenom="Antoine",
            budget=15.0,
            duree_stationnement=10,
            preferences={'age': 52, 'type_sortie': 'travail_commerce', 'priorite': 'disponibilite',
                        'description': 'Commercant, longues journees de travail'}
        ),
        
        # --- PROFILS MEDICAL/URGENCE ---
        Car(
            car_id="V6",
            nom="Bernard",
            prenom="Claire",
            budget=20.0,
            duree_stationnement=3,
            preferences={'age': 34, 'type_sortie': 'medical', 'priorite': 'proximite',
                        'description': 'Rendez-vous medical urgent a l\'hopital'}
        ),
        Car(
            car_id="V7",
            nom="Roux",
            prenom="Michel",
            budget=30.0,
            duree_stationnement=2,
            preferences={'age': 67, 'type_sortie': 'medical', 'priorite': 'proximite',
                        'description': 'Retraite, consultation specialiste'}
        ),
        
        # --- PROFILS SHOPPING/LOISIRS ---
        Car(
            car_id="V8",
            nom="Fournier",
            prenom="Julie",
            budget=12.0,
            duree_stationnement=3,
            preferences={'age': 29, 'type_sortie': 'shopping', 'priorite': 'proximite',
                        'description': 'Courses du samedi au centre commercial'}
        ),
        Car(
            car_id="V9",
            nom="Girard",
            prenom="Thomas",
            budget=15.0,
            duree_stationnement=4,
            preferences={'age': 35, 'type_sortie': 'restaurant', 'priorite': 'proximite',
                        'description': 'Diner en famille au restaurant du centre'}
        ),
        Car(
            car_id="V10",
            nom="Lambert",
            prenom="Sarah",
            budget=10.0,
            duree_stationnement=3,
            preferences={'age': 26, 'type_sortie': 'cinema', 'priorite': 'prix',
                        'description': 'Seance de cinema en soiree'}
        ),
        
        # --- PROFILS FAMILLES ---
        Car(
            car_id="V11",
            nom="Bonnet",
            prenom="Nicolas",
            budget=14.0,
            duree_stationnement=2,
            preferences={'age': 40, 'type_sortie': 'ecole', 'priorite': 'rapidite',
                        'description': 'Depot des enfants a l\'ecole puis travail'}
        ),
        Car(
            car_id="V12",
            nom="Mercier",
            prenom="Aurelie",
            budget=20.0,
            duree_stationnement=5,
            preferences={'age': 36, 'type_sortie': 'activites_enfants', 'priorite': 'disponibilite',
                        'description': 'Activites extra-scolaires des enfants'}
        ),
        
        # --- PROFILS VOYAGEURS/GARE ---
        Car(
            car_id="V13",
            nom="Dumont",
            prenom="Francois",
            budget=35.0,
            duree_stationnement=48,
            preferences={'age': 55, 'type_sortie': 'voyage_train', 'priorite': 'securite',
                        'description': 'Deplacement professionnel 2 jours, parking gare'}
        ),
        Car(
            car_id="V14",
            nom="Petit",
            prenom="Camille",
            budget=25.0,
            duree_stationnement=24,
            preferences={'age': 31, 'type_sortie': 'voyage_train', 'priorite': 'prix',
                        'description': 'Week-end a Paris, parking longue duree'}
        ),
        
        # --- PROFILS LIVRAISON/PROFESSIONNEL ---
        Car(
            car_id="V15",
            nom="Garcia",
            prenom="David",
            budget=8.0,
            duree_stationnement=1,
            preferences={'age': 28, 'type_sortie': 'livraison', 'priorite': 'rapidite',
                        'description': 'Livreur, arret rapide pour livraison'}
        ),
        
        # --- PROFILS SENIORS ---
        Car(
            car_id="V16",
            nom="Leroy",
            prenom="Monique",
            budget=12.0,
            duree_stationnement=2,
            preferences={'age': 72, 'type_sortie': 'courses', 'priorite': 'proximite',
                        'description': 'Retraitee, courses alimentaires hebdomadaires'}
        ),
        Car(
            car_id="V17",
            nom="Simon",
            prenom="Gerard",
            budget=15.0,
            duree_stationnement=3,
            preferences={'age': 68, 'type_sortie': 'loisirs', 'priorite': 'proximite',
                        'description': 'Retraite, visite au musee'}
        ),
        
        # --- PROFILS EVENEMENTS ---
        Car(
            car_id="V18",
            nom="Laurent",
            prenom="Marie",
            budget=20.0,
            duree_stationnement=4,
            preferences={'age': 42, 'type_sortie': 'concert', 'priorite': 'disponibilite',
                        'description': 'Concert en soiree, parking securise'}
        ),
        Car(
            car_id="V19",
            nom="Faure",
            prenom="Julien",
            budget=18.0,
            duree_stationnement=3,
            preferences={'age': 33, 'type_sortie': 'sport', 'priorite': 'proximite',
                        'description': 'Match de foot au stade'}
        ),
        
        # --- PROFILS BUDGET SERRE ---
        Car(
            car_id="V20",
            nom="Robin",
            prenom="Stephanie",
            budget=5.0,
            duree_stationnement=2,
            preferences={'age': 24, 'type_sortie': 'entretien_embauche', 'priorite': 'prix',
                        'description': 'Entretien d\'embauche, budget tres limite'}
        ),
    ]
    
    # Connexion des voitures au serveur
    time.sleep(0.5)
    for car in cars:
        if car.connect_to_server():
            desc = car.preferences.get('description', '')
            print(f"[OK] Voiture {car.car_id} ({car.prenom} {car.nom}) - {desc[:40]}...")
        time.sleep(0.3)
    
    return cars

def scenario_reservation_avance(cars):
    """Scenario 1: Reservation a l'avance avec negociation"""
    print("\n" + "="*70)
    print("SCENARIO 1: RESERVATION A L'AVANCE AVEC NEGOCIATION")
    print("Simulation: Travailleurs et etudiants reservant leur place")
    print("="*70 + "\n")
    
    # Selectionner les travailleurs et etudiants (V1-V5)
    workers_students = cars[:5]
    for car in workers_students:
        print(f"  -> {car.prenom} {car.nom}: {car.preferences.get('description', '')}")
        car.request_parking(reservation=True)
        time.sleep(0.2)
    
    # Laisser les offres arriver
    time.sleep(3)
    
    # Chaque voiture negocie automatiquement
    print("\n--- Debut des negociations automatiques ---\n")
    for car in workers_students:
        thread = threading.Thread(target=car.auto_negotiate)
        thread.start()
    
    # Attendre la fin des negociations
    time.sleep(8)

def scenario_temps_reel(cars):
    """Scenario 2: Recherche en temps reel sans reservation"""
    print("\n" + "="*70)
    print("SCENARIO 2: RECHERCHE EN TEMPS REEL")
    print("Simulation: Personnes cherchant une place en urgence (medical, shopping)")
    print("="*70 + "\n")
    
    # Selectionner les profils medical et shopping (V6-V10)
    urgent_cars = cars[5:10]
    for car in urgent_cars:
        print(f"  -> {car.prenom} {car.nom}: {car.preferences.get('description', '')}")
        car.request_parking(reservation=False)
        time.sleep(1)
        
        # Accepter rapidement la meilleure offre
        time.sleep(2)
        best = car.evaluate_offers()
        if best:
            print(f"\n[{car.car_id}] Meilleure offre trouvee: {best['price']}EUR")
            car.accept_offer(best['parking_id'])
        time.sleep(2)

def scenario_negociation_complexe(cars):
    """Scenario 3: Negociations complexes avec annulations"""
    print("\n" + "="*70)
    print("SCENARIO 3: NEGOCIATION COMPLEXE - BUDGET SERRE")
    print("Simulation: Etudiant avec budget tres limite tentant de negocier")
    print("="*70 + "\n")
    
    # Utiliser le profil etudiant avec budget limite (V20 - Stephanie)
    car_exigeante = Car(
        car_id="V21",
        nom="Dupont",
        prenom="Lucas",
        budget=7.0,  # Budget tres bas
        duree_stationnement=4,
        preferences={'age': 20, 'type_sortie': 'universite', 'priorite': 'prix',
                    'description': 'Etudiant sans bourse, budget extremement limite'}
    )
    
    if car_exigeante.connect_to_server():
        print(f"[OK] Voiture exigeante {car_exigeante.car_id} connectee\n")
        print(f"  Profil: {car_exigeante.preferences.get('description', '')}")
        print(f"  Budget: {car_exigeante.budget}EUR pour {car_exigeante.duree_stationnement}h\n")
        
        # Premiere tentative
        car_exigeante.request_parking(reservation=True)
        time.sleep(3)
        
        # Evaluer les offres
        best = car_exigeante.evaluate_offers()
        if best:
            print(f"\n[V21] Meilleure offre: {best['price']}EUR (Budget: {car_exigeante.budget}EUR)")
            
            if best['price'] > car_exigeante.budget:
                print(f"[V21] Prix trop eleve! Tentative de negociation agressive...")
                
                # Proposer 70% du prix
                proposed = best['price'] * 0.7
                car_exigeante.negotiate_with_parking(best['parking_id'], round(proposed, 2))
                time.sleep(2)
                
                # Reevaluer
                new_best = car_exigeante.evaluate_offers()
                if new_best and new_best['price'] > car_exigeante.budget:
                    print(f"[V21] Toujours trop cher! Annulation et nouvelle recherche...")
                    car_exigeante.cancel_negotiation()
                    time.sleep(2)
                    
                    # Nouvelle tentative avec plus de flexibilite
                    car_exigeante.budget = 12.0  # Augmenter le budget
                    print(f"[V21] Nouveau budget (aide familiale): {car_exigeante.budget}EUR")
                    car_exigeante.request_parking(reservation=True)
                    time.sleep(3)
                    
                    final_best = car_exigeante.evaluate_offers()
                    if final_best and final_best['price'] <= car_exigeante.budget:
                        car_exigeante.accept_offer(final_best['parking_id'])
        
        time.sleep(3)
        car_exigeante.disconnect()

def scenario_competition(cars):
    """Scenario 4: Plusieurs voitures pour une seule place"""
    print("\n" + "="*70)
    print("SCENARIO 4: COMPETITION POUR LES DERNIERES PLACES")
    print("Simulation: Parking de concert presque plein, plusieurs conducteurs")
    print("="*70 + "\n")
    
    # Creer un petit parking avec peu de places (salle de concert)
    parking_petit = Parking(
        parking_id="P5",
        nom="Parking Salle de Concert",
        capacite_totale=3,
        prix_base_heure=5.0,
        reduction_fidele=0.05
    )
    parking_petit.connect_to_server()
    time.sleep(1)
    
    # 5 voitures se battent pour 3 places (personnes allant au concert)
    voitures_competition = []
    noms_concert = [
        ("Blanc", "Sophie", "Fan de rock, veut etre proche"),
        ("Noir", "Marc", "Premiere fois au concert"),
        ("Gris", "Lea", "Habituee des concerts"),
        ("Vert", "Hugo", "Vient de loin"),
        ("Bleu", "Chloe", "Rendez-vous avec des amis")
    ]
    
    for i, (nom, prenom, desc) in enumerate(noms_concert):
        car = Car(
            car_id=f"VC{i+1}",
            nom=nom,
            prenom=prenom,
            budget=20.0 + i*5,  # Budgets croissants
            duree_stationnement=3,
            preferences={'type_sortie': 'concert', 'priorite': 'rapidite',
                        'description': desc}
        )
        car.connect_to_server()
        voitures_competition.append(car)
        time.sleep(0.2)
    
    # Toutes demandent en meme temps
    print("\n--- 5 voitures demandent 3 places ---\n")
    for car in voitures_competition:
        print(f"  {car.prenom} {car.nom}: {car.preferences.get('description', '')}")
        car.request_parking(reservation=False)
        time.sleep(0.1)
    
    time.sleep(3)
    
    # Les 3 premières à accepter gagnent
    for car in voitures_competition:
        best = car.evaluate_offers()
        if best:
            car.accept_offer(best['parking_id'])
            time.sleep(0.5)
    
    time.sleep(3)
    
    # Nettoyage
    for car in voitures_competition:
        car.disconnect()
    parking_petit.disconnect()

def main():
    """Fonction principale de simulation"""
    print("\n" + "#"*70)
    print("#" + " "*68 + "#")
    print("#" + " "*12 + "SIMULATION DE GESTION DE PARKINGS" + " "*22 + "#")
    print("#" + " "*10 + "Scenarios de vie reelle - 20 profils" + " "*21 + "#")
    print("#" + " "*68 + "#")
    print("#"*70 + "\n")
    
    # 1. Demarrer le serveur
    print("[DEMARRAGE] Serveur central...")
    server = start_server()
    time.sleep(2)
    
    # 2. Creer et connecter les parkings
    print("\n[CONNEXION] Parkings...")
    parkings = create_parkings()
    time.sleep(2)
    
    # 3. Creer et connecter les voitures
    print("\n[CONNEXION] Voitures (20 profils de vie reelle)...")
    cars = create_cars()
    time.sleep(2)
    
    # 4. Exécuter les scénarios
    try:
        # Scénario 1: Réservation avec négociation
        scenario_reservation_avance(cars)
        time.sleep(3)
        
        # Scénario 2: Temps réel
        scenario_temps_reel(cars)
        time.sleep(3)
        
        # Scénario 3: Négociation complexe
        scenario_negociation_complexe(cars)
        time.sleep(3)
        
        # Scénario 4: Compétition
        scenario_competition(cars)
        time.sleep(3)
        
        # Afficher les statistiques finales
        print("\n" + "="*70)
        print("SIMULATION TERMINÉE - Statistiques finales dans 5 secondes...")
        print("="*70)
        time.sleep(5)
        
    except KeyboardInterrupt:
        print("\n\n[ATTENTION] Interruption par l'utilisateur")
    
    finally:
        # Nettoyage
        print("\n[NETTOYAGE] Fermeture des connexions...")
        for car in cars:
            car.disconnect()
        for parking in parkings:
            parking.disconnect()
        
        time.sleep(2)
        print("\n[TERMINE] Simulation terminee avec succes!\n")

if __name__ == '__main__':
    main()
