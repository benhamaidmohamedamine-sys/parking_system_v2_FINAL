"""
Exemple simple pour tester le système manuellement
Démarrez d'abord le serveur dans un terminal séparé avec : python server.py
Puis exécutez ce fichier : python exemple_simple.py
"""

import time
from car import Car
from parking import Parking

def exemple_simple():
    """Exemple simple : 1 parking et 1 voiture"""
    
    print("\n" + "="*60)
    print("EXEMPLE SIMPLE : 1 Parking + 1 Voiture")
    print("="*60 + "\n")
    
    # Créer un parking
    parking = Parking(
        parking_id="P_Test",
        nom="Parking Test",
        capacite_totale=10,
        prix_base_heure=3.0,
        reduction_fidele=0.10
    )
    
    print("1. Connexion du parking au serveur...")
    if parking.connect_to_server():
        print("   [OK] Parking connecte\n")
        time.sleep(1)
    else:
        print("   ✗ Échec de connexion. Assurez-vous que le serveur est lancé!")
        return
    
    # Créer une voiture
    car = Car(
        car_id="V_Test",
        nom="Test",
        prenom="Utilisateur",
        budget=12.0,
        duree_stationnement=3,
        preferences={'priorite': 'prix'}
    )
    
    print("2. Connexion de la voiture au serveur...")
    if car.connect_to_server():
        print("   [OK] Voiture connectee\n")
        time.sleep(1)
    else:
        print("   ✗ Échec de connexion")
        parking.disconnect()
        return
    
    # Demander un parking
    print("3. Demande de parking...")
    car.request_parking(reservation=True)
    
    # Attendre les offres
    print("   Attente des offres...\n")
    time.sleep(3)
    
    # Evaluer les offres
    print("4. Evaluation des offres...")
    best = car.evaluate_offers()
    
    if best:
        print(f"   Meilleure offre : {best['price']}EUR")
        print(f"   Parking : {best['parking_id']}")
        print(f"   Places disponibles : {best['disponible']}\n")
        
        # Decider d'accepter ou negocier
        if best['price'] <= car.budget:
            print("5. Prix acceptable ! Acceptation de l'offre...")
            car.accept_offer(best['parking_id'])
        else:
            print(f"5. Prix trop eleve (budget: {car.budget}EUR). Negociation...")
            proposed = round(best['price'] * 0.85, 2)
            print(f"   Proposition : {proposed}EUR")
            car.negotiate_with_parking(best['parking_id'], proposed)
            
            time.sleep(2)
            
            # Reevaluer apres negociation
            new_best = car.evaluate_offers()
            if new_best and new_best['price'] <= car.budget:
                print(f"   [OK] Contre-offre acceptee : {new_best['price']}EUR")
                car.accept_offer(new_best['parking_id'])
            else:
                print("   [X] Negociation echouee")
    else:
        print("   ✗ Aucune offre reçue\n")
    
    # Attendre la confirmation
    time.sleep(3)
    
    # Deconnexion
    print("\n6. Deconnexion...")
    car.disconnect()
    parking.disconnect()
    
    print("\n" + "="*60)
    print("[OK] Exemple termine!")
    print("="*60 + "\n")

def exemple_multi_parkings():
    """Exemple avec plusieurs parkings"""
    
    print("\n" + "="*60)
    print("EXEMPLE MULTI-PARKINGS : 3 Parkings + 1 Voiture")
    print("="*60 + "\n")
    
    # Créer plusieurs parkings
    parkings = [
        Parking("P1", "Parking Cher", 20, 5.0),
        Parking("P2", "Parking Moyen", 30, 3.0),
        Parking("P3", "Parking Économique", 40, 2.0),
    ]
    
    print("1. Connexion des parkings...")
    for p in parkings:
        if p.connect_to_server():
            print(f"   [OK] {p.nom} connecte ({p.prix_base_heure}EUR/h)")
        time.sleep(0.5)
    print()
    
    # Créer une voiture
    car = Car(
        car_id="V1",
        nom="Malin",
        prenom="Jean",
        budget=10.0,
        duree_stationnement=2,
        preferences={'priorite': 'prix'}
    )
    
    print("2. Connexion de la voiture...")
    if car.connect_to_server():
        print(f"   [OK] Voiture connectee (Budget: {car.budget}EUR)\n")
        time.sleep(1)
    else:
        for p in parkings:
            p.disconnect()
        return
    
    # Demander un parking
    print("3. Demande envoyee a tous les parkings...")
    car.request_parking(reservation=True)
    
    # Attendre toutes les offres
    print("   Reception des offres...\n")
    time.sleep(3)
    
    # Afficher toutes les offres
    print("4. Offres recues :")
    if car.offers:
        for pid, offer in car.offers.items():
            print(f"   - {pid}: {offer['price']}EUR ({offer['disponible']} places)")
        print()
        
        # Choisir la meilleure
        best = car.evaluate_offers()
        if best:
            print(f"5. Meilleure offre : {best['parking_id']} a {best['price']}EUR")
            
            # Negocier avec les 2 meilleurs
            sorted_offers = sorted(
                car.offers.items(),
                key=lambda x: x[1]['price']
            )[:2]
            
            print("\n6. Negociation avec les 2 meilleurs parkings...")
            for pid, offer in sorted_offers:
                proposed = round(offer['price'] * 0.80, 2)
                print(f"   {pid}: Proposition de {proposed}EUR")
                car.negotiate_with_parking(pid, proposed)
                time.sleep(0.5)
            
            # Attendre les contre-offres
            time.sleep(3)
            
            # Choisir la meilleure apres negociation
            final_best = car.evaluate_offers()
            if final_best:
                print(f"\n7. Acceptation finale : {final_best['parking_id']} a {final_best['price']}EUR")
                car.accept_offer(final_best['parking_id'])
    else:
        print("   [X] Aucune offre recue\n")
    
    # Attendre confirmation
    time.sleep(3)
    
    # Deconnexion
    print("\n8. Deconnexion...")
    car.disconnect()
    for p in parkings:
        p.disconnect()
    
    print("\n" + "="*60)
    print("[OK] Exemple multi-parkings termine!")
    print("="*60 + "\n")

def menu():
    """Menu de selection"""
    print("\n" + "#"*60)
    print("#" + " "*58 + "#")
    print("#" + " "*10 + "EXEMPLES DE GESTION DE PARKINGS" + " "*17 + "#")
    print("#" + " "*58 + "#")
    print("#"*60 + "\n")
    
    print("[IMPORTANT] Assurez-vous que le serveur est lance !")
    print("   Commande : python server.py\n")
    
    print("Choisissez un exemple :")
    print("  1. Simple (1 parking + 1 voiture)")
    print("  2. Multi-parkings (3 parkings + 1 voiture)")
    print("  3. Quitter\n")
    
    choix = input("Votre choix (1-3) : ").strip()
    
    if choix == "1":
        exemple_simple()
    elif choix == "2":
        exemple_multi_parkings()
    elif choix == "3":
        print("\nAu revoir!\n")
    else:
        print("\nChoix invalide!")
        menu()

if __name__ == '__main__':
    menu()
