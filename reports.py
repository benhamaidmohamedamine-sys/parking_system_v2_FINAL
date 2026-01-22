"""
Module de génération de rapports et visualisations
Pour utiliser les graphiques, installez matplotlib : pip install matplotlib
"""

import json
import time
from datetime import datetime
import os

class ReportGenerator:
    """Génère des rapports statistiques du système"""
    
    def __init__(self, output_dir='reports'):
        self.output_dir = output_dir
        self.stats_history = []
        self.negotiations_log = []
        
        # Créer le dossier de sortie
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
    
    def log_negotiation(self, car_id, parking_id, initial_price, final_price, success):
        """Enregistre une négociation"""
        self.negotiations_log.append({
            'timestamp': datetime.now().isoformat(),
            'car_id': car_id,
            'parking_id': parking_id,
            'initial_price': initial_price,
            'final_price': final_price,
            'discount': ((initial_price - final_price) / initial_price * 100) if initial_price > 0 else 0,
            'success': success
        })
    
    def log_stats(self, stats):
        """Enregistre les statistiques à un moment donné"""
        self.stats_history.append({
            'timestamp': datetime.now().isoformat(),
            **stats
        })
    
    def generate_text_report(self):
        """Génère un rapport textuel"""
        filename = f"{self.output_dir}/rapport_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("="*80 + "\n")
            f.write("RAPPORT DE GESTION DE PARKINGS\n")
            f.write("="*80 + "\n\n")
            
            f.write(f"Date de génération : {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n")
            
            # Statistiques générales
            f.write("-" * 80 + "\n")
            f.write("1. STATISTIQUES GÉNÉRALES\n")
            f.write("-" * 80 + "\n")
            
            if self.stats_history:
                latest = self.stats_history[-1]
                f.write(f"Total négociations : {latest.get('total_negotiations', 0)}\n")
                f.write(f"Réservations réussies : {latest.get('successful_reservations', 0)}\n")
                f.write(f"Réservations échouées : {latest.get('failed_reservations', 0)}\n")
                
                success_rate = 0
                total = latest.get('successful_reservations', 0) + latest.get('failed_reservations', 0)
                if total > 0:
                    success_rate = (latest.get('successful_reservations', 0) / total) * 100
                f.write(f"Taux de réussite : {success_rate:.2f}%\n")
                f.write(f"Revenu total : {latest.get('total_revenue', 0):.2f}€\n\n")
            
            # Analyse des négociations
            f.write("-" * 80 + "\n")
            f.write("2. ANALYSE DES NÉGOCIATIONS\n")
            f.write("-" * 80 + "\n")
            
            if self.negotiations_log:
                successful = [n for n in self.negotiations_log if n['success']]
                failed = [n for n in self.negotiations_log if not n['success']]
                
                f.write(f"Nombre de négociations : {len(self.negotiations_log)}\n")
                f.write(f"  - Réussies : {len(successful)}\n")
                f.write(f"  - Échouées : {len(failed)}\n\n")
                
                if successful:
                    avg_discount = sum(n['discount'] for n in successful) / len(successful)
                    f.write(f"Réduction moyenne obtenue : {avg_discount:.2f}%\n")
                    
                    max_discount = max(successful, key=lambda x: x['discount'])
                    f.write(f"Meilleure négociation : {max_discount['discount']:.2f}% "
                           f"(Voiture {max_discount['car_id']} avec Parking {max_discount['parking_id']})\n\n")
            
            # Détails des négociations
            f.write("-" * 80 + "\n")
            f.write("3. DÉTAIL DES NÉGOCIATIONS\n")
            f.write("-" * 80 + "\n\n")
            
            for i, neg in enumerate(self.negotiations_log[-20:], 1):  # 20 dernières
                f.write(f"Négociation #{i}\n")
                f.write(f"  Voiture : {neg['car_id']}\n")
                f.write(f"  Parking : {neg['parking_id']}\n")
                f.write(f"  Prix initial : {neg['initial_price']:.2f}€\n")
                f.write(f"  Prix final : {neg['final_price']:.2f}€\n")
                f.write(f"  Réduction : {neg['discount']:.2f}%\n")
                f.write(f"  Statut : {'[OK] Reussie' if neg['success'] else '[X] Echouee'}\n")
                f.write(f"  Date : {neg['timestamp']}\n\n")
            
            f.write("="*80 + "\n")
            f.write("FIN DU RAPPORT\n")
            f.write("="*80 + "\n")
        
        print(f"[OK] Rapport genere : {filename}")
        return filename
    
    def generate_json_report(self):
        """Génère un rapport JSON pour traitement ultérieur"""
        filename = f"{self.output_dir}/rapport_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        report = {
            'generated_at': datetime.now().isoformat(),
            'stats_history': self.stats_history,
            'negotiations': self.negotiations_log,
            'summary': self._calculate_summary()
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        print(f"[OK] Rapport JSON genere : {filename}")
        return filename
    
    def generate_csv_report(self):
        """Génère un rapport CSV pour Excel"""
        filename = f"{self.output_dir}/negociations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        with open(filename, 'w', encoding='utf-8') as f:
            # En-tête
            f.write("Date,Voiture,Parking,Prix Initial,Prix Final,Réduction %,Succès\n")
            
            # Données
            for neg in self.negotiations_log:
                f.write(f"{neg['timestamp']},{neg['car_id']},{neg['parking_id']},"
                       f"{neg['initial_price']:.2f},{neg['final_price']:.2f},"
                       f"{neg['discount']:.2f},{1 if neg['success'] else 0}\n")
        
        print(f"[OK] Rapport CSV genere : {filename}")
        return filename
    
    def _calculate_summary(self):
        """Calcule un résumé des statistiques"""
        if not self.negotiations_log:
            return {}
        
        successful = [n for n in self.negotiations_log if n['success']]
        
        return {
            'total_negotiations': len(self.negotiations_log),
            'successful_negotiations': len(successful),
            'success_rate': (len(successful) / len(self.negotiations_log) * 100) if self.negotiations_log else 0,
            'average_discount': sum(n['discount'] for n in successful) / len(successful) if successful else 0,
            'total_savings': sum(n['initial_price'] - n['final_price'] for n in successful),
        }
    
    def print_summary(self):
        """Affiche un résumé dans la console"""
        summary = self._calculate_summary()
        
        print("\n" + "="*70)
        print("RESUME DES NEGOCIATIONS")
        print("="*70)
        print(f"Total de négociations : {summary.get('total_negotiations', 0)}")
        print(f"Négociations réussies : {summary.get('successful_negotiations', 0)}")
        print(f"Taux de réussite : {summary.get('success_rate', 0):.2f}%")
        print(f"Réduction moyenne : {summary.get('average_discount', 0):.2f}%")
        print(f"Économies totales : {summary.get('total_savings', 0):.2f}€")
        print("="*70 + "\n")
    
    def generate_all_reports(self):
        """Genere tous les types de rapports"""
        print("\n[INFO] Generation des rapports...\n")
        self.generate_text_report()
        self.generate_json_report()
        self.generate_csv_report()
        self.print_summary()
        print("\n[OK] Tous les rapports ont ete generes!\n")

# Fonction pour créer des visualisations (nécessite matplotlib)
def create_visualizations(report_generator):
    """
    Crée des graphiques de visualisation
    Nécessite : pip install matplotlib
    """
    try:
        import matplotlib.pyplot as plt
        import matplotlib.dates as mdates
        from datetime import datetime
    except ImportError:
        print("[ATTENTION] matplotlib non installe. Installez-le avec : pip install matplotlib")
        return
    
    if not report_generator.negotiations_log:
        print("Pas de données à visualiser")
        return
    
    # Préparer les données
    timestamps = [datetime.fromisoformat(n['timestamp']) for n in report_generator.negotiations_log]
    discounts = [n['discount'] for n in report_generator.negotiations_log]
    success = [1 if n['success'] else 0 for n in report_generator.negotiations_log]
    
    # Créer une figure avec plusieurs graphiques
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('Analyse des Négociations de Parking', fontsize=16, fontweight='bold')
    
    # Graphique 1 : Évolution des réductions dans le temps
    ax1.plot(timestamps, discounts, marker='o', linestyle='-', color='blue', alpha=0.6)
    ax1.set_title('Évolution des réductions obtenues')
    ax1.set_xlabel('Temps')
    ax1.set_ylabel('Réduction (%)')
    ax1.grid(True, alpha=0.3)
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
    plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45)
    
    # Graphique 2 : Taux de réussite cumulé
    cumulative_success = []
    running_total = 0
    for i, s in enumerate(success, 1):
        running_total += s
        cumulative_success.append((running_total / i) * 100)
    
    ax2.plot(timestamps, cumulative_success, color='green', linewidth=2)
    ax2.set_title('Taux de réussite cumulé')
    ax2.set_xlabel('Temps')
    ax2.set_ylabel('Taux de réussite (%)')
    ax2.grid(True, alpha=0.3)
    ax2.set_ylim([0, 105])
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
    plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45)
    
    # Graphique 3 : Distribution des réductions
    ax3.hist(discounts, bins=20, color='orange', alpha=0.7, edgecolor='black')
    ax3.set_title('Distribution des réductions')
    ax3.set_xlabel('Réduction (%)')
    ax3.set_ylabel('Nombre de négociations')
    ax3.grid(True, alpha=0.3, axis='y')
    
    # Graphique 4 : Comparaison succès/échecs
    success_count = sum(success)
    failure_count = len(success) - success_count
    
    ax4.pie([success_count, failure_count], 
            labels=['Réussies', 'Échouées'],
            colors=['#2ecc71', '#e74c3c'],
            autopct='%1.1f%%',
            startangle=90)
    ax4.set_title('Proportion de négociations réussies/échouées')
    
    plt.tight_layout()
    
    # Sauvegarder
    filename = f"{report_generator.output_dir}/visualisation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"[OK] Visualisation generee : {filename}")
    
    # Afficher (optionnel)
    # plt.show()

# Exemple d'utilisation
if __name__ == '__main__':
    # Créer un générateur de rapports
    reporter = ReportGenerator()
    
    # Simuler quelques négociations
    import random
    
    for i in range(20):
        car_id = f"V{random.randint(1, 5)}"
        parking_id = f"P{random.randint(1, 4)}"
        initial = random.uniform(10, 30)
        discount = random.uniform(0, 20)
        final = initial * (1 - discount/100)
        success = random.random() > 0.3
        
        reporter.log_negotiation(car_id, parking_id, initial, final, success)
        time.sleep(0.1)
    
    # Générer tous les rapports
    reporter.generate_all_reports()
    
    # Créer les visualisations
    create_visualizations(reporter)
