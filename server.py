import socket
import json
import threading
import time
from datetime import datetime

class CentralServer:
    def __init__(self, host='localhost', port=5000):
        """
        Serveur central qui gère les négociations entre parkings et voitures
        
        Args:
            host: Adresse du serveur
            port: Port d'écoute
        """
        self.host = host
        self.port = port
        self.server_socket = None
        
        # Dictionnaires pour stocker les connexions
        self.parkings = {}  # {parking_id: {'socket': socket, 'info': {...}}}
        self.cars = {}      # {car_id: {'socket': socket, 'profile': {...}}}
        
        # Gestion des négociations en cours
        self.negotiations = {}  # {car_id: {'parkings': [ids], 'status': ...}}
        
        # Locks pour la synchronisation
        self.parkings_lock = threading.Lock()
        self.cars_lock = threading.Lock()
        self.negotiations_lock = threading.Lock()
        
        # Statistiques
        self.stats = {
            'total_negotiations': 0,
            'successful_reservations': 0,
            'failed_reservations': 0,
            'total_revenue': 0.0
        }
    
    def start(self):
        """Démarre le serveur"""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(10)
        
        print(f"\n{'='*60}")
        print(f"SERVEUR CENTRAL DE GESTION DE PARKINGS")
        print(f"{'='*60}")
        print(f"Serveur démarré sur {self.host}:{self.port}")
        print(f"En attente de connexions...\n")
        
        # Thread pour afficher les statistiques
        stats_thread = threading.Thread(target=self.display_stats_periodically)
        stats_thread.daemon = True
        stats_thread.start()
        
        try:
            while True:
                client_socket, address = self.server_socket.accept()
                print(f"[SERVEUR] Nouvelle connexion depuis {address}")
                
                # Créer un thread pour gérer ce client
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, address)
                )
                client_thread.daemon = True
                client_thread.start()
        except KeyboardInterrupt:
            print("\n[SERVEUR] Arrêt du serveur...")
            self.stop()
    
    def handle_client(self, client_socket, address):
        """Gère la communication avec un client (parking ou voiture)"""
        buffer = ""
        client_id = None
        client_type = None
        
        try:
            while True:
                data = client_socket.recv(4096).decode('utf-8')
                if not data:
                    break
                
                buffer += data
                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)
                    if line:
                        message = json.loads(line)
                        response = self.process_message(message, client_socket)
                        
                        # Récupérer l'ID et le type du client
                        if message.get('type') == 'REGISTER_PARKING':
                            client_id = message['parking_id']
                            client_type = 'parking'
                        elif message.get('type') == 'REGISTER_CAR':
                            client_id = message['car_id']
                            client_type = 'car'
        except Exception as e:
            # Ignorer les erreurs de déconnexion normales
            if "10054" not in str(e) and "10053" not in str(e):
                print(f"[SERVEUR] Erreur avec {address}: {e}")
        finally:
            # Nettoyer la connexion
            if client_id:
                self.remove_client(client_id, client_type)
            client_socket.close()
            print(f"[SERVEUR] Connexion fermée: {address}")
    
    def process_message(self, message, client_socket):
        """Traite les messages reçus"""
        msg_type = message.get('type')
        
        if msg_type == 'REGISTER_PARKING':
            return self.register_parking(message, client_socket)
        elif msg_type == 'REGISTER_CAR':
            return self.register_car(message, client_socket)
        elif msg_type == 'REQUEST_PARKING':
            return self.handle_parking_request(message)
        elif msg_type == 'SEND_OFFER':
            return self.forward_offer_to_car(message)
        elif msg_type == 'NEGOTIATE':
            return self.handle_negotiation(message)
        elif msg_type == 'COUNTER_NEGOTIATE':
            return self.handle_counter_negotiation(message)
        elif msg_type == 'SEND_COUNTER_OFFER':
            return self.forward_counter_offer(message)
        elif msg_type == 'SEND_FINAL_PRICE':
            return self.forward_final_price(message)
        elif msg_type == 'REJECT_NEGOTIATION':
            return self.forward_rejection(message)
        elif msg_type == 'ACCEPT_OFFER':
            return self.handle_accept_offer(message)
        elif msg_type == 'CONFIRM_RESERVATION':
            return self.forward_confirmation(message)
        elif msg_type == 'RESERVATION_FAILED':
            return self.forward_failure(message)
        elif msg_type == 'CANCEL_NEGOTIATION':
            return self.handle_cancel_negotiation(message)
        elif msg_type == 'UPDATE_STATUS':
            return self.update_parking_status(message)
        elif msg_type == 'DISCONNECT':
            return None
    
    def register_parking(self, message, socket):
        """Enregistre un parking"""
        parking_id = message['parking_id']
        info = message['info']
        
        with self.parkings_lock:
            self.parkings[parking_id] = {
                'socket': socket,
                'info': info,
                'connected_at': datetime.now()
            }
        
        print(f"[SERVEUR] Parking {parking_id} enregistre ({info['nom']}) - "
              f"{info['places_disponibles']} places disponibles")
        return {'status': 'registered'}
    
    def register_car(self, message, socket):
        """Enregistre une voiture"""
        car_id = message['car_id']
        profile = message['profile']
        
        with self.cars_lock:
            self.cars[car_id] = {
                'socket': socket,
                'profile': profile,
                'connected_at': datetime.now()
            }
        
        print(f"[SERVEUR] Voiture {car_id} enregistree "
              f"({profile['prenom']} {profile['nom']}) - Budget: {profile['budget']}EUR")
        return {'status': 'registered'}
    
    def handle_parking_request(self, message):
        """Gère une demande de parking"""
        car_id = message['car_id']
        reservation = message.get('reservation', False)
        duree = message['duree']
        
        with self.negotiations_lock:
            self.stats['total_negotiations'] += 1
            self.negotiations[car_id] = {
                'status': 'active',
                'reservation': reservation,
                'parkings_contacted': [],
                'started_at': datetime.now()
            }
        
        print(f"\n[SERVEUR] Nouvelle demande de Voiture {car_id}")
        print(f"  Type: {'Réservation' if reservation else 'Temps réel'}")
        print(f"  Durée: {duree}h")
        
        # Obtenir le profil de la voiture
        with self.cars_lock:
            car_profile = self.cars.get(car_id, {}).get('profile', {})
        
        # Diffuser la demande à tous les parkings
        with self.parkings_lock:
            parkings_list = list(self.parkings.items())
        
        print(f"  Diffusion à {len(parkings_list)} parking(s)...")
        
        for parking_id, parking_data in parkings_list:
            # Vérifier si le parking a des places
            if parking_data['info']['places_disponibles'] > 0:
                request_msg = {
                    'type': 'REQUEST_OFFER',
                    'car_id': car_id,
                    'duree': duree,
                    'profile': car_profile,
                    'reservation': reservation
                }
                
                self.send_to_client(parking_data['socket'], request_msg)
                
                with self.negotiations_lock:
                    self.negotiations[car_id]['parkings_contacted'].append(parking_id)
        
        return {'status': 'request_sent'}
    
    def forward_offer_to_car(self, message):
        """Transmet une offre de parking à une voiture"""
        car_id = message['car_id']
        parking_id = message['parking_id']
        
        with self.cars_lock:
            if car_id in self.cars:
                offer_msg = {
                    'type': 'OFFER',
                    'parking_id': parking_id,
                    'price': message['price'],
                    'original_price': message.get('original_price'),
                    'disponible': message['disponible'],
                    'nom': message.get('nom', f'Parking {parking_id}')
                }
                
                self.send_to_client(self.cars[car_id]['socket'], offer_msg)
                return {'status': 'forwarded'}
        
        return {'status': 'car_not_found'}
    
    def handle_negotiation(self, message):
        """Gère une demande de négociation"""
        car_id = message['car_id']
        parking_id = message['parking_id']
        proposed_price = message['proposed_price']
        
        print(f"\n[SERVEUR] Negociation: Voiture {car_id} -> Parking {parking_id}")
        print(f"  Prix propose: {proposed_price}EUR")
        
        with self.parkings_lock:
            if parking_id in self.parkings:
                negotiate_msg = {
                    'type': 'NEGOTIATE_REQUEST',
                    'car_id': car_id,
                    'proposed_price': proposed_price,
                    'duree': message.get('duree', 1)
                }
                
                self.send_to_client(self.parkings[parking_id]['socket'], negotiate_msg)
                return {'status': 'forwarded'}
        
        return {'status': 'parking_not_found'}
    
    def handle_counter_negotiation(self, message):
        """Gère une contre-contre-offre de la voiture"""
        car_id = message['car_id']
        parking_id = message['parking_id']
        proposed_price = message['proposed_price']
        
        print(f"\n[SERVEUR] Contre-contre-offre: Voiture {car_id} -> Parking {parking_id}")
        print(f"  Prix propose: {proposed_price}EUR")
        
        with self.parkings_lock:
            if parking_id in self.parkings:
                counter_msg = {
                    'type': 'COUNTER_NEGOTIATE_REQUEST',
                    'car_id': car_id,
                    'proposed_price': proposed_price,
                    'duree': message.get('duree', 1)
                }
                
                self.send_to_client(self.parkings[parking_id]['socket'], counter_msg)
                return {'status': 'forwarded'}
        
        return {'status': 'parking_not_found'}
    
    def forward_counter_offer(self, message):
        """Transmet une contre-offre à une voiture"""
        car_id = message['car_id']
        parking_id = message['parking_id']
        new_price = message['new_price']
        is_final = message.get('final', False)
        
        if is_final:
            print(f"[SERVEUR] Offre FINALE: Parking {parking_id} -> Voiture {car_id}: {new_price}EUR")
        else:
            print(f"[SERVEUR] Contre-offre: Parking {parking_id} -> Voiture {car_id}: {new_price}EUR")
        
        with self.cars_lock:
            if car_id in self.cars:
                counter_msg = {
                    'type': 'COUNTER_OFFER',
                    'parking_id': parking_id,
                    'new_price': new_price,
                    'final': is_final
                }
                
                self.send_to_client(self.cars[car_id]['socket'], counter_msg)
                return {'status': 'forwarded'}
        
        return {'status': 'car_not_found'}
    
    def forward_final_price(self, message):
        """Transmet le prix final après négociations"""
        car_id = message['car_id']
        parking_id = message['parking_id']
        final_price = message['final_price']
        
        print(f"[SERVEUR] PRIX FINAL: Parking {parking_id} -> Voiture {car_id}: {final_price}EUR")
        
        with self.cars_lock:
            if car_id in self.cars:
                final_msg = {
                    'type': 'FINAL_PRICE',
                    'parking_id': parking_id,
                    'final_price': final_price,
                    'message': message.get('message', 'Prix final')
                }
                
                self.send_to_client(self.cars[car_id]['socket'], final_msg)
                return {'status': 'forwarded'}
        
        return {'status': 'car_not_found'}
    
    def forward_rejection(self, message):
        """Transmet un rejet de négociation"""
        car_id = message['car_id']
        parking_id = message['parking_id']
        
        print(f"[SERVEUR] Rejet: Parking {parking_id} -> Voiture {car_id}")
        
        with self.cars_lock:
            if car_id in self.cars:
                reject_msg = {
                    'type': 'NEGOTIATION_REJECTED',
                    'parking_id': parking_id,
                    'reason': message.get('reason', 'Prix non acceptable')
                }
                
                self.send_to_client(self.cars[car_id]['socket'], reject_msg)
                return {'status': 'forwarded'}
        
        return {'status': 'car_not_found'}
    
    def handle_accept_offer(self, message):
        """Gère l'acceptation d'une offre par une voiture"""
        car_id = message['car_id']
        parking_id = message['parking_id']
        price = message['price']
        
        print(f"\n[SERVEUR] Acceptation: Voiture {car_id} -> Parking {parking_id} ({price}EUR)")
        
        # Obtenir la durée depuis le profil
        with self.cars_lock:
            duree = self.cars.get(car_id, {}).get('profile', {}).get('duree_stationnement', 1)
        
        with self.parkings_lock:
            if parking_id in self.parkings:
                accept_msg = {
                    'type': 'ACCEPT_RESERVATION',
                    'car_id': car_id,
                    'price': price,
                    'duree': duree
                }
                
                self.send_to_client(self.parkings[parking_id]['socket'], accept_msg)
                return {'status': 'forwarded'}
        
        return {'status': 'parking_not_found'}
    
    def forward_confirmation(self, message):
        """Transmet la confirmation de réservation"""
        car_id = message['car_id']
        parking_id = message['parking_id']
        price = message['price']
        
        print(f"[SERVEUR] Confirmation: Parking {parking_id} -> Voiture {car_id}")
        
        # Mettre à jour les statistiques
        with self.negotiations_lock:
            if car_id in self.negotiations:
                self.negotiations[car_id]['status'] = 'completed'
                self.stats['successful_reservations'] += 1
                self.stats['total_revenue'] += price
        
        with self.cars_lock:
            if car_id in self.cars:
                confirm_msg = {
                    'type': 'RESERVATION_CONFIRMED',
                    'parking_id': parking_id,
                    'price': price,
                    'reservation_id': message.get('reservation_id')
                }
                
                self.send_to_client(self.cars[car_id]['socket'], confirm_msg)
                return {'status': 'forwarded'}
        
        return {'status': 'car_not_found'}
    
    def forward_failure(self, message):
        """Transmet l'échec de réservation"""
        car_id = message['car_id']
        
        print(f"[SERVEUR] Echec de reservation pour Voiture {car_id}")
        
        with self.negotiations_lock:
            if car_id in self.negotiations:
                self.negotiations[car_id]['status'] = 'failed'
                self.stats['failed_reservations'] += 1
        
        with self.cars_lock:
            if car_id in self.cars:
                fail_msg = {
                    'type': 'RESERVATION_FAILED',
                    'reason': message.get('reason', 'Erreur inconnue')
                }
                
                self.send_to_client(self.cars[car_id]['socket'], fail_msg)
                return {'status': 'forwarded'}
        
        return {'status': 'car_not_found'}
    
    def handle_cancel_negotiation(self, message):
        """Gère l'annulation d'une négociation"""
        car_id = message['car_id']
        
        print(f"[SERVEUR] Annulation de negociation: Voiture {car_id}")
        
        with self.negotiations_lock:
            if car_id in self.negotiations:
                parkings_contacted = self.negotiations[car_id]['parkings_contacted']
                self.negotiations[car_id]['status'] = 'cancelled'
                
                # Informer tous les parkings contactés
                for parking_id in parkings_contacted:
                    with self.parkings_lock:
                        if parking_id in self.parkings:
                            cancel_msg = {
                                'type': 'CANCEL_REQUEST',
                                'car_id': car_id
                            }
                            self.send_to_client(self.parkings[parking_id]['socket'], cancel_msg)
        
        return {'status': 'cancelled'}
    
    def update_parking_status(self, message):
        """Met à jour le statut d'un parking"""
        parking_id = message['parking_id']
        
        with self.parkings_lock:
            if parking_id in self.parkings:
                self.parkings[parking_id]['info']['places_disponibles'] = message['places_disponibles']
        
        return {'status': 'updated'}
    
    def send_to_client(self, client_socket, message):
        """Envoie un message à un client"""
        try:
            message_json = json.dumps(message)
            client_socket.sendall(message_json.encode('utf-8') + b'\n')
        except Exception as e:
            print(f"[SERVEUR] Erreur d'envoi: {e}")
    
    def remove_client(self, client_id, client_type):
        """Supprime un client déconnecté"""
        if client_type == 'parking':
            with self.parkings_lock:
                if client_id in self.parkings:
                    del self.parkings[client_id]
                    print(f"[SERVEUR] Parking {client_id} déconnecté")
        elif client_type == 'car':
            with self.cars_lock:
                if client_id in self.cars:
                    del self.cars[client_id]
                    print(f"[SERVEUR] Voiture {client_id} déconnectée")
    
    def display_stats_periodically(self):
        """Affiche les statistiques périodiquement"""
        while True:
            time.sleep(30)  # Toutes les 30 secondes
            self.display_stats()
    
    def display_stats(self):
        """Affiche les statistiques actuelles"""
        with self.parkings_lock:
            nb_parkings = len(self.parkings)
            total_places = sum(p['info']['capacite_totale'] for p in self.parkings.values())
            places_disponibles = sum(p['info']['places_disponibles'] for p in self.parkings.values())
        
        with self.cars_lock:
            nb_cars = len(self.cars)
        
        with self.negotiations_lock:
            active_negotiations = sum(1 for n in self.negotiations.values() if n['status'] == 'active')
        
        print(f"\n{'='*60}")
        print(f"STATISTIQUES DU SERVEUR")
        print(f"{'='*60}")
        print(f"Parkings connectés: {nb_parkings}")
        print(f"Places totales: {total_places} | Disponibles: {places_disponibles}")
        print(f"Voitures connectées: {nb_cars}")
        print(f"Négociations actives: {active_negotiations}")
        print(f"Total négociations: {self.stats['total_negotiations']}")
        print(f"Réservations réussies: {self.stats['successful_reservations']}")
        print(f"Réservations échouées: {self.stats['failed_reservations']}")
        print(f"Revenu total: {self.stats['total_revenue']:.2f}EUR")
        print(f"{'='*60}\n")
    
    def stop(self):
        """Arrête le serveur"""
        if self.server_socket:
            self.server_socket.close()
        print("[SERVEUR] Serveur arrêté")

if __name__ == '__main__':
    server = CentralServer()
    server.start()
