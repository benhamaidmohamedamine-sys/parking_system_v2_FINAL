import socket
import json
import threading
import time
from datetime import datetime

class Car:
    def __init__(self, car_id, nom, prenom, budget, duree_stationnement, preferences=None):
        """
        Initialise une voiture intelligente avec son profil
        
        Args:
            car_id: Identifiant unique de la voiture
            nom: Nom du conducteur
            prenom: Prénom du conducteur
            budget: Budget maximum pour le stationnement
            duree_stationnement: Durée prévue en heures
            preferences: Dict avec age, type_sortie, distance_max, etc.
        """
        self.car_id = car_id
        self.nom = nom
        self.prenom = prenom
        self.budget = budget
        self.duree_stationnement = duree_stationnement
        self.preferences = preferences or {}
        
        # Socket pour communiquer avec le serveur
        self.socket = None
        self.server_host = 'localhost'
        self.server_port = 5000
        
        # Stockage des offres reçues
        self.offers = {}
        self.negotiation_active = False
        self.best_offer = None
        self.lock = threading.Lock()
        
    def connect_to_server(self):
        """Connexion au serveur central"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.server_host, self.server_port))
            print(f"[Voiture {self.car_id}] Connectée au serveur central")
            
            # Envoyer les informations de la voiture
            self.send_message({
                'type': 'REGISTER_CAR',
                'car_id': self.car_id,
                'profile': self.get_profile()
            })
            
            # Démarrer le thread d'écoute
            listener_thread = threading.Thread(target=self.listen_to_server)
            listener_thread.daemon = True
            listener_thread.start()
            
            return True
        except Exception as e:
            print(f"[Voiture {self.car_id}] Erreur de connexion: {e}")
            return False
    
    def get_profile(self):
        """Retourne le profil complet de la voiture"""
        return {
            'car_id': self.car_id,
            'nom': self.nom,
            'prenom': self.prenom,
            'budget': self.budget,
            'duree_stationnement': self.duree_stationnement,
            'preferences': self.preferences
        }
    
    def send_message(self, message):
        """Envoie un message au serveur"""
        try:
            message_json = json.dumps(message)
            self.socket.sendall(message_json.encode('utf-8') + b'\n')
        except Exception as e:
            print(f"[Voiture {self.car_id}] Erreur d'envoi: {e}")
    
    def listen_to_server(self):
        """Écoute les messages du serveur"""
        buffer = ""
        while True:
            try:
                data = self.socket.recv(4096).decode('utf-8')
                if not data:
                    print(f"[Voiture {self.car_id}] Connexion fermée par le serveur")
                    break
                
                buffer += data
                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)
                    if line:
                        message = json.loads(line)
                        self.handle_message(message)
            except Exception as e:
                print(f"[Voiture {self.car_id}] Erreur de réception: {e}")
                break
    
    def handle_message(self, message):
        """Traite les messages reçus du serveur"""
        msg_type = message.get('type')
        
        if msg_type == 'OFFER':
            self.handle_offer(message)
        elif msg_type == 'COUNTER_OFFER':
            self.handle_counter_offer(message)
        elif msg_type == 'RESERVATION_CONFIRMED':
            self.handle_reservation_confirmed(message)
        elif msg_type == 'RESERVATION_FAILED':
            self.handle_reservation_failed(message)
        elif msg_type == 'NEGOTIATION_REJECTED':
            self.handle_negotiation_rejected(message)
        elif msg_type == 'FINAL_PRICE':
            self.handle_final_price(message)
    
    def handle_offer(self, message):
        """Traite une offre de parking"""
        parking_id = message['parking_id']
        price = message['price']
        disponible = message['disponible']
        
        with self.lock:
            self.offers[parking_id] = {
                'price': price,
                'disponible': disponible,
                'timestamp': time.time(),
                'original_price': message.get('original_price', price)
            }
        
        print(f"[Voiture {self.car_id}] Offre reçue de Parking {parking_id}: "
              f"{price}€ pour {self.duree_stationnement}h (Places: {disponible})")
    
    def handle_counter_offer(self, message):
        """Traite une contre-offre après négociation"""
        parking_id = message['parking_id']
        new_price = message['new_price']
        
        with self.lock:
            if parking_id in self.offers:
                old_price = self.offers[parking_id]['price']
                self.offers[parking_id]['price'] = new_price
                self.offers[parking_id]['counter_offer'] = True
                self.offers[parking_id]['negotiation_round'] = self.offers[parking_id].get('negotiation_round', 0) + 1
        
        print(f"[Voiture {self.car_id}] Contre-offre de Parking {parking_id}: {new_price}€")
        
        # Auto-répondre avec une contre-contre-offre si le prix est encore trop élevé
        if new_price > self.budget:
            # Calculer combien on peut encore négocier
            negotiation_round = self.offers[parking_id].get('negotiation_round', 1)
            
            if negotiation_round < 3:  # Maximum 3 rounds de négociation
                # Proposer un prix entre notre budget et la contre-offre
                my_counter = (self.budget + new_price) / 2
                my_counter = round(my_counter, 2)
                
                print(f"[Voiture {self.car_id}] Prix encore trop élevé, contre-contre-offre: {my_counter}€")
                time.sleep(0.5)  # Petit délai pour simuler la réflexion
                self.send_counter_offer(parking_id, my_counter)
            else:
                print(f"[Voiture {self.car_id}] Limite de négociation atteinte avec {parking_id}")
        elif new_price <= self.budget * 0.95:  # Si le prix est acceptable
            print(f"[Voiture {self.car_id}] Contre-offre acceptable ! Acceptation dans 1 seconde...")
            time.sleep(1)
            self.accept_offer(parking_id)
    
    def handle_reservation_confirmed(self, message):
        """Traite la confirmation de réservation"""
        parking_id = message['parking_id']
        price = message['price']
        
        print(f"\n{'='*50}")
        print(f"[Voiture {self.car_id}] RESERVATION CONFIRMEE")
        print(f"  Parking: {parking_id}")
        print(f"  Prix final: {price}EUR")
        print(f"  Durée: {self.duree_stationnement}h")
        print(f"{'='*50}\n")
        
        self.best_offer = {
            'parking_id': parking_id,
            'price': price
        }
        self.negotiation_active = False
    
    def handle_reservation_failed(self, message):
        """Traite l'échec de réservation"""
        reason = message.get('reason', 'Inconnu')
        print(f"[Voiture {self.car_id}] ✗ Réservation échouée: {reason}")
    
    def handle_negotiation_rejected(self, message):
        """Traite le rejet d'une négociation"""
        parking_id = message['parking_id']
        reason = message.get('reason', 'Prix trop bas')
        
        print(f"[Voiture {self.car_id}] Négociation rejetée par Parking {parking_id}: {reason}")
        
        with self.lock:
            if parking_id in self.offers:
                self.offers[parking_id]['rejected'] = True
    
    def handle_final_price(self, message):
        """Traite l'offre de prix final du parking après négociation"""
        parking_id = message['parking_id']
        final_price = message['final_price']
        
        print(f"[Voiture {self.car_id}] Prix FINAL de Parking {parking_id}: {final_price}EUR")
        
        with self.lock:
            if parking_id in self.offers:
                self.offers[parking_id]['price'] = final_price
                self.offers[parking_id]['final'] = True
        
        # Decider d'accepter ou refuser
        if final_price <= self.budget:
            print(f"[Voiture {self.car_id}] Prix final acceptable, acceptation!")
            time.sleep(0.5)
            self.accept_offer(parking_id)
        else:
            print(f"[Voiture {self.car_id}] Prix final trop eleve ({final_price}EUR > {self.budget}EUR)")
            with self.lock:
                self.offers[parking_id]['rejected'] = True
    
    def request_parking(self, reservation=False):
        """
        Demande une place de parking
        
        Args:
            reservation: True pour réservation à l'avance, False pour temps réel
        """
        self.negotiation_active = True
        
        message = {
            'type': 'REQUEST_PARKING',
            'car_id': self.car_id,
            'reservation': reservation,
            'duree': self.duree_stationnement,
            'budget': self.budget,
            'preferences': self.preferences,
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"\n[Voiture {self.car_id}] Demande de parking (Réservation: {reservation})")
        print(f"  Budget: {self.budget}€, Durée: {self.duree_stationnement}h")
        
        self.send_message(message)
    
    def send_counter_offer(self, parking_id, proposed_price):
        """
        Envoie une contre-contre-offre au parking
        
        Args:
            parking_id: ID du parking
            proposed_price: Prix proposé par la voiture
        """
        message = {
            'type': 'COUNTER_NEGOTIATE',
            'car_id': self.car_id,
            'parking_id': parking_id,
            'proposed_price': proposed_price,
            'duree': self.duree_stationnement
        }
        
        print(f"[Voiture {self.car_id}] Contre-contre-offre a Parking {parking_id}: {proposed_price}EUR")
        self.send_message(message)
    
    def negotiate_with_parking(self, parking_id, proposed_price):
        """
        Négocie avec un parking spécifique
        
        Args:
            parking_id: ID du parking
            proposed_price: Prix proposé par la voiture
        """
        message = {
            'type': 'NEGOTIATE',
            'car_id': self.car_id,
            'parking_id': parking_id,
            'proposed_price': proposed_price,
            'duree': self.duree_stationnement
        }
        
        print(f"[Voiture {self.car_id}] Négociation avec Parking {parking_id}: propose {proposed_price}€")
        self.send_message(message)
    
    def accept_offer(self, parking_id):
        """Accepte une offre de parking"""
        with self.lock:
            if parking_id not in self.offers:
                print(f"[Voiture {self.car_id}] Aucune offre du Parking {parking_id}")
                return
            
            offer = self.offers[parking_id]
        
        message = {
            'type': 'ACCEPT_OFFER',
            'car_id': self.car_id,
            'parking_id': parking_id,
            'price': offer['price']
        }
        
        print(f"[Voiture {self.car_id}] Acceptation de l'offre du Parking {parking_id}")
        self.send_message(message)
    
    def cancel_negotiation(self):
        """Annule toutes les négociations en cours"""
        message = {
            'type': 'CANCEL_NEGOTIATION',
            'car_id': self.car_id
        }
        
        print(f"[Voiture {self.car_id}] Annulation des négociations")
        self.send_message(message)
        
        with self.lock:
            self.offers.clear()
            self.negotiation_active = False
    
    def evaluate_offers(self):
        """Évalue les offres et retourne la meilleure"""
        with self.lock:
            if not self.offers:
                return None
            
            # Filtrer les offres rejetées et non disponibles
            valid_offers = {
                pid: offer for pid, offer in self.offers.items()
                if not offer.get('rejected', False) and offer['disponible'] > 0
            }
            
            if not valid_offers:
                return None
            
            # Trouver l'offre avec le meilleur prix
            best_parking = min(valid_offers.items(), key=lambda x: x[1]['price'])
            
            return {
                'parking_id': best_parking[0],
                'price': best_parking[1]['price'],
                'disponible': best_parking[1]['disponible']
            }
    
    def auto_negotiate(self):
        """Stratégie de négociation automatique avec contre-offres multiples"""
        time.sleep(2)  # Attendre les offres initiales
        
        with self.lock:
            offers_list = list(self.offers.items())
        
        if not offers_list:
            print(f"[Voiture {self.car_id}] Aucune offre reçue")
            return
        
        print(f"\n[Voiture {self.car_id}] Analyse de {len(offers_list)} offre(s)")
        
        # Stratégie 1 : Si une offre est très bonne (< 70% budget), accepter direct
        for parking_id, offer in offers_list:
            price = offer['price']
            if price <= self.budget * 0.7 and offer['disponible'] > 0:
                print(f"[Voiture {self.car_id}] Excellent prix ({price}EUR), acceptation immediate!")
                self.accept_offer(parking_id)
                return
        
        # Stratégie 2 : Trouver la meilleure offre et négocier
        best = self.evaluate_offers()
        if not best:
            print(f"[Voiture {self.car_id}] Aucune offre disponible")
            return
        
        best_price = best['price']
        best_parking = best['parking_id']
        
        print(f"[Voiture {self.car_id}] Meilleure offre: {best_parking} a {best_price}EUR (Budget: {self.budget}EUR)")
        
        # Stratégie 3 : Négociation progressive
        if best_price <= self.budget:
            # Prix acceptable mais on essaie de négocier
            print(f"[Voiture {self.car_id}] Prix dans le budget, tentative de négociation pour économiser...")
            
            # Proposer 80% du prix
            my_offer = round(best_price * 0.80, 2)
            self.negotiate_with_parking(best_parking, my_offer)
            
            # Attendre la contre-offre (gérée automatiquement par handle_counter_offer)
            time.sleep(3)
            
            # Vérifier si on a obtenu une meilleure offre ou un prix final
            with self.lock:
                current_offer = self.offers.get(best_parking, {})
                if current_offer.get('final'):
                    # C'est le prix final, déjà géré par handle_final_price
                    return
                elif not current_offer.get('rejected'):
                    # On accepte si toujours disponible
                    new_price = current_offer.get('price', best_price)
                    if new_price <= self.budget:
                        print(f"[Voiture {self.car_id}] Negociation reussie, acceptation a {new_price}EUR!")
                        self.accept_offer(best_parking)
                        return
        
        else:
            # Prix trop eleve, negociation agressive
            print(f"[Voiture {self.car_id}] Prix au-dessus du budget, negociation agressive...")
            
            # Proposer notre budget max - 5%
            my_offer = round(self.budget * 0.95, 2)
            self.negotiate_with_parking(best_parking, my_offer)
            
            # Attendre les contre-offres (jusqu'à 3 rounds)
            time.sleep(4)
            
            # Vérifier le résultat final
            with self.lock:
                current_offer = self.offers.get(best_parking, {})
                final_price = current_offer.get('price', best_price)
                
                if current_offer.get('rejected'):
                    print(f"[Voiture {self.car_id}] Negociation echouee avec {best_parking}")
                    # Essayer avec le deuxieme meilleur parking
                    self.try_second_best_parking()
                elif final_price <= self.budget:
                    print(f"[Voiture {self.car_id}] Accord trouve a {final_price}EUR!")
                    self.accept_offer(best_parking)
                else:
                    print(f"[Voiture {self.car_id}] Prix final ({final_price}EUR) toujours trop eleve")
                    self.try_second_best_parking()
    
    def try_second_best_parking(self):
        """Essaie de négocier avec le deuxième meilleur parking"""
        with self.lock:
            valid_offers = {
                pid: offer for pid, offer in self.offers.items()
                if not offer.get('rejected', False) and offer['disponible'] > 0
            }
        
        if len(valid_offers) < 2:
            print(f"[Voiture {self.car_id}] Pas d'alternative disponible, annulation...")
            self.cancel_negotiation()
            return
        
        # Trier par prix
        sorted_offers = sorted(valid_offers.items(), key=lambda x: x[1]['price'])
        second_best = sorted_offers[1]  # Deuxième meilleur
        
        parking_id = second_best[0]
        price = second_best[1]['price']
        
        print(f"[Voiture {self.car_id}] Tentative avec {parking_id} (2eme choix) a {price}EUR")
        
        if price <= self.budget:
            self.accept_offer(parking_id)
        else:
            my_offer = round(self.budget * 0.95, 2)
            self.negotiate_with_parking(parking_id, my_offer)
            time.sleep(3)
            
            # Dernière chance
            with self.lock:
                final_offer = self.offers.get(parking_id, {})
                if final_offer.get('price', price) <= self.budget:
                    self.accept_offer(parking_id)
                else:
                    print(f"[Voiture {self.car_id}] Aucune solution trouvée, abandon...")
    
    def disconnect(self):
        """Déconnexion du serveur"""
        if self.socket:
            try:
                self.send_message({'type': 'DISCONNECT', 'car_id': self.car_id})
                time.sleep(0.1)  # Laisser le temps au serveur de traiter
                self.socket.shutdown(socket.SHUT_RDWR)
                self.socket.close()
                print(f"[Voiture {self.car_id}] Déconnectée")
            except:
                pass
