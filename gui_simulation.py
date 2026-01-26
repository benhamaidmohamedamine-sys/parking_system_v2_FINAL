"""
Interface graphique en temps reel pour le systeme de gestion de parkings
Visualisation des parkings, voitures et negociations
"""

import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import time
import queue
import random
from datetime import datetime

from car import Car
from parking import Parking
from server import CentralServer


class ParkingGUI:
    """Interface graphique principale"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Systeme de Gestion de Parkings - Simulation en Temps Reel")
        self.root.geometry("1400x800")
        self.root.configure(bg='#1a1a2e')
        
        # Files de messages pour communication thread-safe
        self.message_queue = queue.Queue()
        
        # Donnees
        self.parkings = {}
        self.cars = {}
        self.parking_objects = []
        self.car_objects = []
        self.server = None
        self.simulation_running = False
        
        # Carrousel
        self.car_scroll_offset = 0
        self.cars_per_page = 6
        
        # Creer l'interface
        self.create_widgets()
        
        # Demarrer la mise a jour periodique
        self.update_gui()
        
    def create_widgets(self):
        """Cree tous les widgets de l'interface"""
        
        # Titre principal
        title_frame = tk.Frame(self.root, bg='#1a1a2e')
        title_frame.pack(fill=tk.X, padx=10, pady=10)
        
        title = tk.Label(title_frame, text="SIMULATION PARKING EN TEMPS REEL",
                        font=('Arial', 20, 'bold'), fg='#00d4ff', bg='#1a1a2e')
        title.pack()
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#1a1a2e')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Colonne gauche - Parkings
        left_frame = tk.Frame(main_frame, bg='#16213e', relief=tk.RIDGE, bd=2)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(left_frame, text="PARKINGS", font=('Arial', 14, 'bold'),
                fg='#00ff88', bg='#16213e').pack(pady=10)
        
        self.parking_canvas = tk.Canvas(left_frame, bg='#16213e', 
                                        highlightthickness=0, width=350, height=500)
        self.parking_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Colonne centrale - Voitures avec carrousel
        center_frame = tk.Frame(main_frame, bg='#16213e', relief=tk.RIDGE, bd=2)
        center_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        # Header voitures avec compteur
        car_header = tk.Frame(center_frame, bg='#16213e')
        car_header.pack(fill=tk.X, pady=10)
        
        tk.Label(car_header, text="VOITURES", font=('Arial', 14, 'bold'),
                fg='#ffcc00', bg='#16213e').pack(side=tk.LEFT, padx=20)
        
        self.car_count_label = tk.Label(car_header, text="(0 voitures)",
                                        font=('Arial', 10), fg='#888', bg='#16213e')
        self.car_count_label.pack(side=tk.LEFT)
        
        # Canvas voitures
        self.car_canvas = tk.Canvas(center_frame, bg='#16213e',
                                    highlightthickness=0, width=400, height=450)
        self.car_canvas.pack(fill=tk.BOTH, expand=True, padx=10)
        self.car_canvas.bind("<Button-1>", self.on_car_click)
        
        # Boutons carrousel
        carousel_frame = tk.Frame(center_frame, bg='#16213e')
        carousel_frame.pack(fill=tk.X, pady=10)
        
        self.prev_btn = tk.Button(carousel_frame, text="< PRECEDENT",
                                  font=('Arial', 10, 'bold'),
                                  bg='#2a2a4a', fg='white',
                                  command=self.prev_cars, width=12)
        self.prev_btn.pack(side=tk.LEFT, padx=20)
        
        self.page_label = tk.Label(carousel_frame, text="Page 1/1",
                                   font=('Arial', 10), fg='#888', bg='#16213e')
        self.page_label.pack(side=tk.LEFT, expand=True)
        
        self.next_btn = tk.Button(carousel_frame, text="SUIVANT >",
                                  font=('Arial', 10, 'bold'),
                                  bg='#2a2a4a', fg='white',
                                  command=self.next_cars, width=12)
        self.next_btn.pack(side=tk.RIGHT, padx=20)
        
        # Colonne droite - Log des negociations
        right_frame = tk.Frame(main_frame, bg='#16213e', relief=tk.RIDGE, bd=2)
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        tk.Label(right_frame, text="NEGOCIATIONS EN DIRECT", font=('Arial', 14, 'bold'),
                fg='#ff6b6b', bg='#16213e').pack(pady=10)
        
        self.log_text = scrolledtext.ScrolledText(right_frame, width=45, height=28,
                                                   bg='#0f0f23', fg='#00ff00',
                                                   font=('Consolas', 9),
                                                   state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tags pour colorer le texte
        self.log_text.tag_configure('info', foreground='#00d4ff')
        self.log_text.tag_configure('success', foreground='#00ff88')
        self.log_text.tag_configure('warning', foreground='#ffcc00')
        self.log_text.tag_configure('error', foreground='#ff6b6b')
        self.log_text.tag_configure('nego', foreground='#ff99ff')
        
        # Barre de controle
        control_frame = tk.Frame(self.root, bg='#1a1a2e')
        control_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.start_btn = tk.Button(control_frame, text="DEMARRER SIMULATION",
                                   font=('Arial', 12, 'bold'),
                                   bg='#00ff88', fg='#1a1a2e',
                                   command=self.start_simulation,
                                   width=20, height=2)
        self.start_btn.pack(side=tk.LEFT, padx=10)
        
        self.stop_btn = tk.Button(control_frame, text="ARRETER",
                                  font=('Arial', 12, 'bold'),
                                  bg='#ff6b6b', fg='white',
                                  command=self.stop_simulation,
                                  width=15, height=2,
                                  state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=10)
        
        self.add_car_btn = tk.Button(control_frame, text="+ AJOUTER VOITURE",
                                     font=('Arial', 12, 'bold'),
                                     bg='#ffcc00', fg='#1a1a2e',
                                     command=self.add_random_car,
                                     width=18, height=2,
                                     state=tk.DISABLED)
        self.add_car_btn.pack(side=tk.LEFT, padx=10)
        
        # Statistiques
        stats_frame = tk.Frame(control_frame, bg='#16213e', relief=tk.RIDGE, bd=1)
        stats_frame.pack(side=tk.RIGHT, padx=10)
        
        self.stats_label = tk.Label(stats_frame, 
                                    text="Reservations: 0 | Negociations: 0 | Echecs: 0",
                                    font=('Arial', 11), fg='white', bg='#16213e',
                                    padx=20, pady=10)
        self.stats_label.pack()
    
    def prev_cars(self):
        """Page precedente du carrousel"""
        if self.car_scroll_offset > 0:
            self.car_scroll_offset -= self.cars_per_page
            
    def next_cars(self):
        """Page suivante du carrousel"""
        total_cars = len(self.cars)
        if self.car_scroll_offset + self.cars_per_page < total_cars:
            self.car_scroll_offset += self.cars_per_page
    
    def on_car_click(self, event):
        """Gere le clic sur une voiture pour afficher son profil"""
        # Trouver quelle voiture a ete cliquee
        car_list = list(self.cars.items())
        start = self.car_scroll_offset
        end = min(start + self.cars_per_page, len(car_list))
        
        y_start = 20
        card_height = 70
        
        for i, (cid, cdata) in enumerate(car_list[start:end]):
            card_y = y_start + i * card_height
            if card_y <= event.y <= card_y + 60:
                self.show_car_profile(cid, cdata)
                break
                
    def show_car_profile(self, car_id, car_data):
        """Affiche le profil detaille d'une voiture"""
        popup = tk.Toplevel(self.root)
        popup.title(f"Profil - {car_data.get('prenom', '')} {car_data.get('nom', '')}")
        popup.geometry("400x350")
        popup.configure(bg='#1a1a2e')
        popup.transient(self.root)
        popup.grab_set()
        
        # Centrer la popup
        popup.geometry("+%d+%d" % (self.root.winfo_x() + 500, self.root.winfo_y() + 200))
        
        # Header
        header = tk.Frame(popup, bg='#16213e')
        header.pack(fill=tk.X, padx=10, pady=10)
        
        status = car_data.get('status', 'waiting')
        if status == 'reserved':
            status_color = '#00ff88'
            status_text = 'RESERVE'
        elif status == 'negotiating':
            status_color = '#ffcc00'
            status_text = 'EN NEGOCIATION'
        elif status == 'searching':
            status_color = '#00d4ff'
            status_text = 'RECHERCHE'
        elif status == 'failed':
            status_color = '#ff6b6b'
            status_text = 'ECHEC'
        else:
            status_color = '#888888'
            status_text = 'EN ATTENTE'
        
        tk.Label(header, text=f"Voiture {car_id}",
                font=('Arial', 16, 'bold'), fg=status_color, bg='#16213e').pack()
        
        tk.Label(header, text=status_text,
                font=('Arial', 10), fg=status_color, bg='#16213e').pack()
        
        # Infos
        info_frame = tk.Frame(popup, bg='#1a1a2e')
        info_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        infos = [
            ("Conducteur", f"{car_data.get('prenom', '')} {car_data.get('nom', '')}"),
            ("Budget", f"{car_data.get('budget', 0)} EUR"),
            ("Duree souhaitee", f"{car_data.get('duree', 0)} heures"),
            ("Motif", car_data.get('description', 'Non specifie')),
            ("Statut", status_text),
        ]
        
        # Ajouter parking si reserve
        if status == 'reserved' and 'parking_reserve' in car_data:
            infos.append(("Parking", car_data['parking_reserve']))
            infos.append(("Prix final", f"{car_data.get('prix_final', 0)} EUR"))
        
        for label, value in infos:
            row = tk.Frame(info_frame, bg='#1a1a2e')
            row.pack(fill=tk.X, pady=5)
            
            tk.Label(row, text=f"{label}:", font=('Arial', 10, 'bold'),
                    fg='#888', bg='#1a1a2e', width=15, anchor='w').pack(side=tk.LEFT)
            tk.Label(row, text=value, font=('Arial', 10),
                    fg='white', bg='#1a1a2e', anchor='w').pack(side=tk.LEFT)
        
        # Bouton fermer
        tk.Button(popup, text="FERMER", font=('Arial', 11, 'bold'),
                 bg='#2a2a4a', fg='white', command=popup.destroy,
                 width=15).pack(pady=20)
        
    def log_message(self, message, tag='info'):
        """Ajoute un message au log"""
        self.message_queue.put((message, tag))
        
    def update_gui(self):
        """Met a jour l'interface periodiquement"""
        # Traiter les messages en attente
        while not self.message_queue.empty():
            try:
                message, tag = self.message_queue.get_nowait()
                self.log_text.configure(state=tk.NORMAL)
                timestamp = datetime.now().strftime("%H:%M:%S")
                self.log_text.insert(tk.END, f"[{timestamp}] {message}\n", tag)
                self.log_text.see(tk.END)
                self.log_text.configure(state=tk.DISABLED)
            except queue.Empty:
                break
        
        # Synchroniser les donnees des parkings
        self.sync_parking_data()
        
        # Mettre a jour les visualisations
        self.draw_parkings()
        self.draw_cars()
        self.update_stats()
        
        # Planifier la prochaine mise a jour
        self.root.after(100, self.update_gui)
    
    def sync_parking_data(self):
        """Synchronise les donnees GUI avec les vrais objets Parking"""
        for parking in self.parking_objects:
            pid = parking.parking_id
            if pid in self.parkings:
                self.parkings[pid]['disponible'] = parking.places_disponibles
    
    def update_stats(self):
        """Met a jour les statistiques"""
        reservations = sum(1 for c in self.cars.values() if c.get('status') == 'reserved')
        negociations = sum(1 for c in self.cars.values() if c.get('status') == 'negotiating')
        echecs = sum(1 for c in self.cars.values() if c.get('status') == 'failed')
        
        self.stats_label.configure(
            text=f"Reservations: {reservations} | Negociations: {negociations} | Echecs: {echecs}"
        )
        
    def draw_parkings(self):
        """Dessine les parkings sur le canvas"""
        self.parking_canvas.delete("all")
        
        x, y = 30, 30
        for i, (pid, pdata) in enumerate(self.parkings.items()):
            # Calculer le taux d'occupation
            capacity = pdata.get('capacite', 50)
            available = pdata.get('disponible', capacity)
            occupation = ((capacity - available) / capacity) * 100 if capacity > 0 else 0
            
            # Couleur selon occupation
            if occupation >= 80:
                color = '#ff4444'
                status_color = '#ff6b6b'
            elif occupation >= 50:
                color = '#ffaa00'
                status_color = '#ffcc00'
            else:
                color = '#00cc66'
                status_color = '#00ff88'
            
            # Dessiner le parking
            self.parking_canvas.create_rectangle(x, y, x+300, y+100,
                                                  fill='#2a2a4a', outline=color, width=3)
            
            # Icone P
            self.parking_canvas.create_text(x+25, y+50, text="P",
                                            font=('Arial', 24, 'bold'), fill=color)
            
            # Nom
            self.parking_canvas.create_text(x+160, y+25, 
                                            text=pdata.get('nom', pid),
                                            font=('Arial', 11, 'bold'), fill='white')
            
            # Barre de progression
            bar_width = 180
            bar_x = x + 55
            bar_y = y + 45
            
            self.parking_canvas.create_rectangle(bar_x, bar_y, bar_x+bar_width, bar_y+20,
                                                  fill='#1a1a2e', outline='#444')
            
            fill_width = (occupation / 100) * bar_width
            if fill_width > 0:
                self.parking_canvas.create_rectangle(bar_x, bar_y, 
                                                      bar_x+fill_width, bar_y+20,
                                                      fill=color, outline='')
            
            self.parking_canvas.create_text(bar_x + bar_width/2, bar_y+10,
                                            text=f"{occupation:.0f}%",
                                            font=('Arial', 9, 'bold'), fill='white')
            
            # Places et prix
            self.parking_canvas.create_text(x+160, y+80,
                                            text=f"Places: {available}/{capacity} | {pdata.get('prix', 0):.2f} EUR/h",
                                            font=('Arial', 9), fill='#aaa')
            
            # Indicateur
            self.parking_canvas.create_oval(x+280, y+10, x+295, y+25,
                                            fill=status_color, outline='')
            
            y += 115
            
    def draw_cars(self):
        """Dessine les voitures avec carrousel"""
        self.car_canvas.delete("all")
        
        car_list = list(self.cars.items())
        total_cars = len(car_list)
        
        # Mettre a jour le compteur
        self.car_count_label.configure(text=f"({total_cars} voitures)")
        
        # Pagination
        total_pages = max(1, (total_cars + self.cars_per_page - 1) // self.cars_per_page)
        current_page = (self.car_scroll_offset // self.cars_per_page) + 1
        self.page_label.configure(text=f"Page {current_page}/{total_pages}")
        
        # Voitures a afficher
        start = self.car_scroll_offset
        end = min(start + self.cars_per_page, total_cars)
        
        x, y = 20, 20
        for i, (cid, cdata) in enumerate(car_list[start:end]):
            status = cdata.get('status', 'waiting')
            
            if status == 'reserved':
                color = '#00ff88'
                status_text = 'RESERVE'
            elif status == 'negotiating':
                color = '#ffcc00'
                status_text = 'NEGOCIE'
            elif status == 'searching':
                color = '#00d4ff'
                status_text = 'CHERCHE'
            elif status == 'failed':
                color = '#ff6b6b'
                status_text = 'ECHEC'
            else:
                color = '#888888'
                status_text = 'ATTENTE'
            
            # Card voiture (cliquable)
            self.car_canvas.create_rectangle(x, y, x+360, y+60,
                                             fill='#2a2a4a', outline=color, width=2,
                                             tags=f"car_{cid}")
            
            # Nom
            nom = f"{cdata.get('prenom', '')} {cdata.get('nom', cid)}"
            self.car_canvas.create_text(x+100, y+18,
                                        text=nom[:25],
                                        font=('Arial', 10, 'bold'), fill='white',
                                        tags=f"car_{cid}")
            
            # Infos
            budget = cdata.get('budget', 0)
            duree = cdata.get('duree', 0)
            self.car_canvas.create_text(x+100, y+38,
                                        text=f"Budget: {budget} EUR | {duree}h",
                                        font=('Arial', 9), fill='#aaa',
                                        tags=f"car_{cid}")
            
            # Badge statut
            badge_x = x + 290
            self.car_canvas.create_rectangle(badge_x, y+15, badge_x+60, y+40,
                                             fill=color, outline='',
                                             tags=f"car_{cid}")
            self.car_canvas.create_text(badge_x+30, y+27,
                                        text=status_text,
                                        font=('Arial', 7, 'bold'), fill='#1a1a2e',
                                        tags=f"car_{cid}")
            
            # Hint clic
            self.car_canvas.create_text(x+180, y+52,
                                        text="Cliquer pour details",
                                        font=('Arial', 7), fill='#555',
                                        tags=f"car_{cid}")
            
            y += 70
        
    def start_simulation(self):
        """Demarre la simulation"""
        self.simulation_running = True
        self.start_btn.configure(state=tk.DISABLED)
        self.stop_btn.configure(state=tk.NORMAL)
        self.add_car_btn.configure(state=tk.NORMAL)
        
        self.log_message("=== DEMARRAGE DE LA SIMULATION ===", 'success')
        
        sim_thread = threading.Thread(target=self.run_simulation, daemon=True)
        sim_thread.start()
        
    def stop_simulation(self):
        """Arrete la simulation"""
        self.simulation_running = False
        self.start_btn.configure(state=tk.NORMAL)
        self.stop_btn.configure(state=tk.DISABLED)
        self.add_car_btn.configure(state=tk.DISABLED)
        
        self.log_message("=== SIMULATION ARRETEE ===", 'error')
        
        for car in self.car_objects:
            try:
                car.disconnect()
            except:
                pass
        for parking in self.parking_objects:
            try:
                parking.disconnect()
            except:
                pass
                
        self.car_objects = []
        self.parking_objects = []
        self.cars = {}
        self.parkings = {}
        self.car_scroll_offset = 0
        
    def run_simulation(self):
        """Execute la simulation"""
        # Demarrer le serveur
        self.log_message("Demarrage du serveur central...", 'info')
        self.server = CentralServer()
        server_thread = threading.Thread(target=self.server.start, daemon=True)
        server_thread.start()
        time.sleep(1)
        
        # Creer les parkings avec prix plus realistes
        self.log_message("Creation des parkings...", 'info')
        parking_configs = [
            ("P1", "Parking Centre-Ville", 50, 2.50),   # Centre = plus cher
            ("P2", "Parking Gare", 80, 1.80),           # Gare = moyen
            ("P3", "Parking Universite", 100, 1.20),    # Universite = pas cher
            ("P4", "Parking Commercial", 120, 2.00),    # Commercial = moyen-cher
        ]
        
        for pid, nom, cap, prix in parking_configs:
            p = Parking(pid, nom, cap, prix)
            if p.connect_to_server():
                self.parking_objects.append(p)
                self.parkings[pid] = {
                    'nom': nom,
                    'capacite': cap,
                    'disponible': cap,
                    'prix': prix
                }
                self.log_message(f"[OK] {nom} ({cap} places, {prix} EUR/h)", 'success')
            time.sleep(0.3)
            
        time.sleep(1)
        
        # Creer quelques voitures initiales
        self.log_message("Arrivee des premieres voitures...", 'info')
        
        initial_cars = [
            ("V1", "Martin", "Sophie", 12.0, 3, "Shopping du samedi"),
            ("V2", "Dubois", "Pierre", 8.0, 2, "Courses rapides"),
            ("V3", "Bernard", "Marie", 15.0, 4, "Rendez-vous medical"),
        ]
        
        for cid, nom, prenom, budget, duree, desc in initial_cars:
            if not self.simulation_running:
                break
            self.create_car(cid, nom, prenom, budget, duree, desc)
            time.sleep(2)
            
        # Arrivees aleatoires
        car_counter = 4
        while self.simulation_running:
            time.sleep(random.uniform(4, 8))
            if self.simulation_running and len(self.cars) < 30:
                car_counter += 1
                self.add_random_car_internal(car_counter)
                
    def create_car(self, cid, nom, prenom, budget, duree, desc):
        """Cree et connecte une voiture"""
        car = CarWithCallback(cid, nom, prenom, budget, duree,
                             {'description': desc},
                             gui_callback=self.on_car_event)
        
        if car.connect_to_server():
            self.car_objects.append(car)
            self.cars[cid] = {
                'nom': nom,
                'prenom': prenom,
                'budget': budget,
                'duree': duree,
                'description': desc,
                'status': 'searching'
            }
            self.log_message(f"[VOITURE] {prenom} {nom} (budget: {budget} EUR, {duree}h)", 'warning')
            
            threading.Thread(target=self.car_search, args=(car,), daemon=True).start()
            
    def car_search(self, car):
        """Gere la recherche de parking pour une voiture"""
        time.sleep(1)
        self.cars[car.car_id]['status'] = 'searching'
        self.log_message(f"[{car.car_id}] Recherche d'une place...", 'info')
        
        car.request_parking(reservation=True)
        time.sleep(3)
        
        self.cars[car.car_id]['status'] = 'negotiating'
        self.log_message(f"[{car.car_id}] Analyse des offres...", 'nego')
        
        car.auto_negotiate()
        
        time.sleep(2)
        if car.best_offer:
            self.cars[car.car_id]['status'] = 'reserved'
            parking_id = car.best_offer['parking_id']
            price = car.best_offer['price']
            self.cars[car.car_id]['parking_reserve'] = parking_id
            self.cars[car.car_id]['prix_final'] = price
            self.log_message(f"[{car.car_id}] RESERVE - {parking_id} a {price:.2f} EUR", 'success')
        else:
            self.cars[car.car_id]['status'] = 'failed'
            self.log_message(f"[{car.car_id}] Echec - aucune place", 'error')
            
    def add_random_car(self):
        """Ajoute une voiture aleatoire (bouton)"""
        if self.simulation_running:
            car_id = len(self.car_objects) + 1
            threading.Thread(target=self.add_random_car_internal, 
                           args=(car_id,), daemon=True).start()
            
    def add_random_car_internal(self, car_id):
        """Ajoute une voiture aleatoire avec budget realiste"""
        noms = ["Dupont", "Martin", "Bernard", "Thomas", "Robert", "Petit", "Durand",
                "Moreau", "Simon", "Laurent", "Michel", "Garcia", "David", "Bertrand"]
        prenoms = ["Jean", "Marie", "Pierre", "Sophie", "Lucas", "Emma", "Hugo",
                   "Lea", "Louis", "Chloe", "Antoine", "Julie", "Nicolas", "Camille"]
        descriptions = [
            "Courses du weekend",
            "Rendez-vous travail",
            "Visite medicale",
            "Cinema en soiree",
            "Restaurant avec amis",
            "Shopping",
            "Reunion importante",
            "Cours a l'universite",
            "Entretien d'embauche",
            "Visite familiale"
        ]
        
        cid = f"V{car_id}"
        nom = random.choice(noms)
        prenom = random.choice(prenoms)
        # Budgets plus realistes (5-20 EUR)
        budget = round(random.uniform(5, 20), 1)
        duree = random.randint(1, 5)
        desc = random.choice(descriptions)
        
        self.create_car(cid, nom, prenom, budget, duree, desc)
        
    def on_car_event(self, car_id, event_type, data):
        """Callback pour les evenements des voitures"""
        if event_type == 'offer':
            self.log_message(f"[{car_id}] Offre: {data['parking']} - {data['price']:.2f} EUR", 'info')
            
    def run(self):
        """Lance l'application"""
        self.root.mainloop()


class CarWithCallback(Car):
    """Extension de Car avec callbacks pour l'interface graphique"""
    
    def __init__(self, car_id, nom, prenom, budget, duree, preferences, gui_callback=None):
        super().__init__(car_id, nom, prenom, budget, duree, preferences)
        self.gui_callback = gui_callback
        
    def handle_offer(self, message):
        """Surcharge pour notifier l'interface"""
        super().handle_offer(message)
        if self.gui_callback:
            self.gui_callback(self.car_id, 'offer', {
                'parking': message['parking_id'],
                'price': message['price']
            })


def main():
    """Point d'entree principal"""
    print("\n" + "="*60)
    print("INTERFACE GRAPHIQUE - SIMULATION DE PARKINGS")
    print("="*60 + "\n")
    
    app = ParkingGUI()
    app.run()


if __name__ == '__main__':
    main()
