from scapy.all import sniff, IP, TCP, UDP, ICMP
from datetime import datetime
import threading
from alert import Alert

class ScanDetector:
    def __init__(self, database):
        self.db = database
        self.syn_counts = {}
        self.udp_counts = {}
        self.icmp_counts = {}
    
    def analyze_packet(self, packet):
        if IP in packet:
            src_ip = packet[IP].src
            
            # Détection SYN Scan
            if TCP in packet and packet[TCP].flags == 2:  # SYN flag only
                self._detect_syn_scan(src_ip)
            
            # Détection UDP Scan
            elif UDP in packet:
                self._detect_udp_scan(src_ip)
            
            # Détection ICMP Sweep
            elif ICMP in packet:
                self._detect_icmp_sweep(src_ip)
    
    def _detect_syn_scan(self, src_ip):
        current_time = datetime.now()
        
        if src_ip not in self.syn_counts:
            self.syn_counts[src_ip] = []
        
        self.syn_counts[src_ip].append(current_time)
        
        # Garder seulement les 30 dernières secondes
        self.syn_counts[src_ip] = [
            t for t in self.syn_counts[src_ip] 
            if (current_time - t).seconds < 30
        ]
        
        if len(self.syn_counts[src_ip]) > 10:  # Seuil
            alert = Alert("Rouge", src_ip, "SYN Scan détecté")
            self.db.add_alert(alert.level, alert.source_ip, alert.description)
            self.db.update_attacker(src_ip)
            print(f"[ALERTE ROUGE] {src_ip} - SYN Scan")
    
    def _detect_udp_scan(self, src_ip):
        current_time = datetime.now()
        
        if src_ip not in self.udp_counts:
            self.udp_counts[src_ip] = []
        
        self.udp_counts[src_ip].append(current_time)
        
        self.udp_counts[src_ip] = [
            t for t in self.udp_counts[src_ip] 
            if (current_time - t).seconds < 20
        ]
        
        if len(self.udp_counts[src_ip]) > 15:
            alert = Alert("Orange", src_ip, "UDP Scan détecté")
            self.db.add_alert(alert.level, alert.source_ip, alert.description)
            self.db.update_attacker(src_ip)
            print(f"[ALERTE ORANGE] {src_ip} - UDP Scan")
    
    def _detect_icmp_sweep(self, src_ip):
        current_time = datetime.now()
        
        if src_ip not in self.icmp_counts:
            self.icmp_counts[src_ip] = []
        
        self.icmp_counts[src_ip].append(current_time)
        
        self.icmp_counts[src_ip] = [
            t for t in self.icmp_counts[src_ip] 
            if (current_time - t).seconds < 15
        ]
        
        if len(self.icmp_counts[src_ip]) > 20:
            alert = Alert("Jaune", src_ip, "ICMP Sweep détecté")
            self.db.add_alert(alert.level, alert.source_ip, alert.description)
            self.db.update_attacker(src_ip)
            print(f"[ALERTE JAUNE] {src_ip} - ICMP Sweep")
    
    def start(self):
        print("[+] Détecteur de scans réseau démarré...")
        sniff(prn=self.analyze_packet, store=0)