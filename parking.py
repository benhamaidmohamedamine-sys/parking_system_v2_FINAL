import socket
import json
import threading
import time
import random
from datetime import datetime, timedelta

class Parking:
    def __init__(self, parking_id, nom, capacite_totale, prix_base_heure, 
                 reduction_fidele=0.1, localisation=None):
        """
        Initialise un parking intelligent
        
        Args:
            parking_id: Identifiant unique du parking
            nom: Nom du parking
            capacite_totale: Nombre total de places
            prix_base_heure: Prix de base par heure
            reduction_fidele: Réduction pour clients fidèles (0.1 = 10%)
            localisation: Dict avec coordonnées ou adresse
        """
        self.parking_id = parking_id
        self.nom = nom
        self.capacite_totale = capacite_totale
        self.places_disponibles = capacite_totale
        self.prix_base_heure = prix_base_heure
        self.reduction_fidele = reduction_fidele
        self.localisation = localisation or {}
        
        # Socket pour communiquer avec le serveur
        self.socket = None
        self.server_host = 'localhost'
        self.server_port = 5000
        
        # Gestion des réservations
        self.reservations = {}
        self.clients_fideles = set()
        self.lock = threading.Lock()
        
        # Politique de prix dynamique
        self.jour_semaine = datetime.now().weekday()  # 0=Lundi, 6=Dimanche
        
    def connect_to_server(self):
        """Connexion au serveur central"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.server_host, self.server_port))
            print(f"[Parking {self.parking_id}] Connecté au serveur central")
            
            # Envoyer les informations du parking
            self.send_message({
                'type': 'REGISTER_PARKING',
                'parking_id': self.parking_id,
                'info': self.get_info()
            })
            
            # Démarrer le thread d'écoute
            listener_thread = threading.Thread(target=self.listen_to_server)
            listener_thread.daemon = True
            listener_thread.start()
            
            return True
        except Exception as e:
            print(f"[Parking {self.parking_id}] Erreur de connexion: {e}")
            return False
    
    def get_info(self):
        """Retourne les informations du parking"""
        return {
            'parking_id': self.parking_id,
            'nom': self.nom,
            'capacite_totale': self.capacite_totale,
            'places_disponibles': self.places_disponibles,
            'prix_base_heure': self.prix_base_heure,
            'localisation': self.localisation
        }
    
    def send_message(self, message):
        """Envoie un message au serveur"""
        try:
            message_json = json.dumps(message)
            self.socket.sendall(message_json.encode('utf-8') + b'\n')
        except Exception as e:
            print(f"[Parking {self.parking_id}] Erreur d'envoi: {e}")
    
    def listen_to_server(self):
        """Écoute les messages du serveur"""
        buffer = ""
        while True:
            try:
                data = self.socket.recv(4096).decode('utf-8')
                if not data:
                    print(f"[Parking {self.parking_id}] Connexion fermée par le serveur")
                    break
                
                buffer += data
                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)
                    if line:
                        message = json.loads(line)
                        self.handle_message(message)
            except Exception as e:
                print(f"[Parking {self.parking_id}] Erreur de réception: {e}")
                break
    
    def handle_message(self, message):
        """Traite les messages reçus du serveur"""
        msg_type = message.get('type')
        
        if msg_type == 'REQUEST_OFFER':
            self.handle_request_offer(message)
        elif msg_type == 'NEGOTIATE_REQUEST':
            self.handle_negotiate_request(message)
        elif msg_type == 'COUNTER_NEGOTIATE_REQUEST':
            self.handle_counter_negotiate_request(message)
        elif msg_type == 'ACCEPT_RESERVATION':
            self.handle_accept_reservation(message)
        elif msg_type == 'CANCEL_REQUEST':
            self.handle_cancel_request(message)
    
    def calculate_dynamic_price(self, duree, car_profile=None):
        """
        Calcule le prix dynamique selon plusieurs facteurs
        
        Args:
            duree: Durée du stationnement en heures
            car_profile: Profil de la voiture (optionnel)
        
        Returns:
            Prix total calculé
        """
        prix = self.prix_base_heure * duree
        
        # Ajustement selon le taux d'occupation
        taux_occupation = 1 - (self.places_disponibles / self.capacite_totale)
        
        if taux_occupation > 0.8:  # Plus de 80% occupé
            prix *= 1.3  # +30%
        elif taux_occupation > 0.6:  # Plus de 60% occupé
            prix *= 1.15  # +15%
        elif taux_occupation < 0.3:  # Moins de 30% occupé
            prix *= 0.9  # -10%
        
        # Ajustement selon le jour de la semaine
        if self.jour_semaine >= 5:  # Weekend (Samedi=5, Dimanche=6)
            prix *= 1.2  # +20% le weekend
        elif self.jour_semaine == 4:  # Vendredi
            prix *= 1.1  # +10% le vendredi
        
        # Réduction pour client fidèle
        if car_profile and car_profile.get('car_id') in self.clients_fideles:
            prix *= (1 - self.reduction_fidele)
            print(f"[Parking {self.parking_id}] Réduction fidélité appliquée: -{self.reduction_fidele*100}%")
        
        # Variation aléatoire légère (-5% à +5%)
        prix *= random.uniform(0.95, 1.05)
        
        return round(prix, 2)
    
    def handle_request_offer(self, message):
        """Répond à une demande d'offre"""
        car_id = message['car_id']
        duree = message['duree']
        car_profile = message.get('profile')
        
        # Calculer le prix
        prix = self.calculate_dynamic_price(duree, car_profile)
        
        # Envoyer l'offre via le serveur
        response = {
            'type': 'SEND_OFFER',
            'parking_id': self.parking_id,
            'car_id': car_id,
            'price': prix,
            'original_price': self.prix_base_heure * duree,
            'disponible': self.places_disponibles,
            'nom': self.nom
        }
        
        print(f"[Parking {self.parking_id}] Offre envoyée à Voiture {car_id}: "
              f"{prix}€ ({self.places_disponibles} places)")
        
        self.send_message(response)
    
    def handle_negotiate_request(self, message):
        """Gère une demande de négociation"""
        car_id = message['car_id']
        proposed_price = message['proposed_price']
        duree = message['duree']
        
        # Calculer le prix actuel et le minimum acceptable
        prix_actuel = self.calculate_dynamic_price(duree)
        prix_minimum = prix_actuel * 0.85  # Descendre jusqu'à -15%
        
        print(f"[Parking {self.parking_id}] Negociation de Voiture {car_id}: "
              f"propose {proposed_price}EUR (prix actuel: {prix_actuel:.2f}EUR, min: {prix_minimum:.2f}EUR)")
        
        if proposed_price >= prix_minimum:
            # Accepter mais proposer un prix intermédiaire (adaptatif)
            # Plus la proposition est proche du prix actuel, moins on concède
            gap = prix_actuel - proposed_price
            concession_rate = 0.6  # On concède 60% de l'écart
            
            new_price = prix_actuel - (gap * concession_rate)
            new_price = round(max(new_price, prix_minimum), 2)
            
            response = {
                'type': 'SEND_COUNTER_OFFER',
                'parking_id': self.parking_id,
                'car_id': car_id,
                'new_price': new_price,
                'accepted': True
            }
            
            reduction = ((prix_actuel - new_price) / prix_actuel * 100)
            print(f"[Parking {self.parking_id}] Contre-offre: {new_price}EUR (-{reduction:.1f}%)")
        else:
            # Rejeter mais proposer le prix minimum
            response = {
                'type': 'SEND_COUNTER_OFFER',
                'parking_id': self.parking_id,
                'car_id': car_id,
                'new_price': prix_minimum,
                'accepted': False,
                'final': True  # C'est notre dernier mot
            }
            
            print(f"[Parking {self.parking_id}] Prix trop bas, offre finale: {prix_minimum:.2f}EUR")
        
        self.send_message(response)
    
    def handle_counter_negotiate_request(self, message):
        """Gère une contre-contre-offre de la voiture"""
        car_id = message['car_id']
        proposed_price = message['proposed_price']
        duree = message['duree']
        
        # Calculer le prix minimum acceptable
        prix_actuel = self.calculate_dynamic_price(duree)
        prix_minimum = prix_actuel * 0.85  # -15% maximum
        
        print(f"[Parking {self.parking_id}] Contre-contre-offre de Voiture {car_id}: {proposed_price}EUR")
        
        if proposed_price >= prix_minimum:
            # On accepte mais on ne descend plus (prix final)
            final_price = max(proposed_price, prix_minimum)
            final_price = round(final_price, 2)
            
            response = {
                'type': 'SEND_FINAL_PRICE',
                'parking_id': self.parking_id,
                'car_id': car_id,
                'final_price': final_price,
                'message': 'Prix final, à prendre ou à laisser'
            }
            
            print(f"[Parking {self.parking_id}] PRIX FINAL: {final_price}EUR")
        else:
            # Vraiment trop bas, on refuse
            response = {
                'type': 'REJECT_NEGOTIATION',
                'parking_id': self.parking_id,
                'car_id': car_id,
                'reason': f'Prix proposé ({proposed_price}€) en dessous du minimum acceptable ({prix_minimum:.2f}€)'
            }
            
            print(f"[Parking {self.parking_id}] Negociation definitivement rejetee")
        
        self.send_message(response)
    
    def handle_accept_reservation(self, message):
        """Gère l'acceptation d'une réservation"""
        car_id = message['car_id']
        price = message['price']
        duree = message.get('duree', 1)
        
        with self.lock:
            if self.places_disponibles > 0:
                self.places_disponibles -= 1
                
                # Enregistrer la réservation
                reservation_id = f"{self.parking_id}_{car_id}_{int(time.time())}"
                self.reservations[reservation_id] = {
                    'car_id': car_id,
                    'price': price,
                    'duree': duree,
                    'timestamp': datetime.now(),
                    'end_time': datetime.now() + timedelta(hours=duree)
                }
                
                # Ajouter aux clients fidèles (simulation simple)
                if random.random() < 0.3:  # 30% de chance
                    self.clients_fideles.add(car_id)
                
                response = {
                    'type': 'CONFIRM_RESERVATION',
                    'parking_id': self.parking_id,
                    'car_id': car_id,
                    'reservation_id': reservation_id,
                    'price': price,
                    'success': True
                }
                
                print(f"[Parking {self.parking_id}] Reservation confirmee pour Voiture {car_id}")
                print(f"  Places restantes: {self.places_disponibles}/{self.capacite_totale}")
            else:
                response = {
                    'type': 'RESERVATION_FAILED',
                    'parking_id': self.parking_id,
                    'car_id': car_id,
                    'reason': 'Plus de places disponibles',
                    'success': False
                }
                
                print(f"[Parking {self.parking_id}] Reservation refusee: parking complet")
        
        self.send_message(response)
    
    def handle_cancel_request(self, message):
        """Gère l'annulation d'une demande"""
        car_id = message['car_id']
        print(f"[Parking {self.parking_id}] Annulation reçue de Voiture {car_id}")
    
    def liberer_place(self, reservation_id):
        """Libère une place après la fin du stationnement"""
        with self.lock:
            if reservation_id in self.reservations:
                del self.reservations[reservation_id]
                self.places_disponibles += 1
                print(f"[Parking {self.parking_id}] Place libérée. "
                      f"Disponibles: {self.places_disponibles}/{self.capacite_totale}")
    
    def update_status(self):
        """Envoie une mise à jour du statut au serveur"""
        message = {
            'type': 'UPDATE_STATUS',
            'parking_id': self.parking_id,
            'places_disponibles': self.places_disponibles,
            'capacite_totale': self.capacite_totale,
            'nb_reservations': len(self.reservations)
        }
        self.send_message(message)
    
    def disconnect(self):
        """Déconnexion du serveur"""
        if self.socket:
            try:
                self.send_message({'type': 'DISCONNECT', 'parking_id': self.parking_id})
                time.sleep(0.1)  # Laisser le temps au serveur de traiter
                self.socket.shutdown(socket.SHUT_RDWR)
                self.socket.close()
                print(f"[Parking {self.parking_id}] Déconnecté")
            except:
                pass
