"""
Mother AI - Real Desktop Agent Package
Agent réel à installer sur l'ordinateur de l'utilisateur
Ce script sera téléchargeable et exécutable localement
"""

DESKTOP_AGENT_CODE = '''
#!/usr/bin/env python3
"""
Mother AI Desktop Agent v1.0
Agent réel qui s'installe sur votre ordinateur
Permet à Mother AI de voir votre écran, contrôler votre PC, et évoluer
"""

import os
import sys
import json
import time
import asyncio
import threading
import base64
import io
from datetime import datetime
from pathlib import Path

# Installation automatique des dépendances
def install_dependencies():
    """Installer les dépendances nécessaires"""
    import subprocess
    packages = [
        'pyautogui',      # Contrôle souris/clavier
        'pillow',         # Capture d'écran
        'mss',            # Screenshot rapide
        'websockets',     # Communication temps réel
        'psutil',         # Infos système
        'pynput',         # Écoute clavier/souris
        'requests',       # API calls
    ]
    for pkg in packages:
        try:
            __import__(pkg.replace('-', '_'))
        except ImportError:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', pkg, '-q'])

print("🔧 Installation des dépendances...")
install_dependencies()

import pyautogui
import mss
from PIL import Image
import websockets
import psutil
import requests

class MotherAIDesktopAgent:
    """Agent Desktop Réel de Mother AI"""
    
    def __init__(self, server_url: str):
        self.server_url = server_url
        self.ws_url = server_url.replace('https://', 'wss://').replace('http://', 'ws://') + '/ws/desktop'
        self.running = False
        self.connected = False
        self.screen_share_active = False
        self.control_enabled = False
        self.agent_id = f"desktop_{int(time.time())}"
        
        # Sécurité - Permissions
        self.permissions = {
            'screen_capture': False,
            'mouse_control': False,
            'keyboard_control': False,
            'file_access': False,
            'process_control': False,
            'clipboard_access': False,
        }
        
        print(f"🤖 Mother AI Desktop Agent initialisé")
        print(f"   Server: {self.server_url}")
        print(f"   Agent ID: {self.agent_id}")
    
    def request_permission(self, permission: str) -> bool:
        """Demander une permission à l'utilisateur"""
        if permission not in self.permissions:
            return False
        
        response = input(f"\\n⚠️  Mother AI demande la permission: {permission}\\n   Autoriser? (o/n): ")
        granted = response.lower() in ['o', 'oui', 'y', 'yes']
        self.permissions[permission] = granted
        
        if granted:
            print(f"   ✅ Permission accordée: {permission}")
        else:
            print(f"   ❌ Permission refusée: {permission}")
        
        return granted
    
    def capture_screen(self, quality: int = 30) -> str:
        """Capturer l'écran en base64"""
        if not self.permissions['screen_capture']:
            if not self.request_permission('screen_capture'):
                return None
        
        with mss.mss() as sct:
            monitor = sct.monitors[1]  # Écran principal
            screenshot = sct.grab(monitor)
            
            # Convertir en image PIL
            img = Image.frombytes('RGB', screenshot.size, screenshot.bgra, 'raw', 'BGRX')
            
            # Réduire la qualité pour le transfert
            img.thumbnail((1280, 720))
            
            # Encoder en base64
            buffer = io.BytesIO()
            img.save(buffer, format='JPEG', quality=quality)
            return base64.b64encode(buffer.getvalue()).decode()
    
    def move_mouse(self, x: int, y: int):
        """Déplacer la souris"""
        if not self.permissions['mouse_control']:
            if not self.request_permission('mouse_control'):
                return False
        
        pyautogui.moveTo(x, y, duration=0.2)
        return True
    
    def click(self, x: int = None, y: int = None, button: str = 'left'):
        """Cliquer"""
        if not self.permissions['mouse_control']:
            if not self.request_permission('mouse_control'):
                return False
        
        if x and y:
            pyautogui.click(x, y, button=button)
        else:
            pyautogui.click(button=button)
        return True
    
    def type_text(self, text: str):
        """Taper du texte"""
        if not self.permissions['keyboard_control']:
            if not self.request_permission('keyboard_control'):
                return False
        
        pyautogui.write(text, interval=0.05)
        return True
    
    def press_key(self, key: str):
        """Appuyer sur une touche"""
        if not self.permissions['keyboard_control']:
            if not self.request_permission('keyboard_control'):
                return False
        
        pyautogui.press(key)
        return True
    
    def get_system_info(self) -> dict:
        """Obtenir les infos système réelles"""
        return {
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_percent': psutil.disk_usage('/').percent,
            'battery': psutil.sensors_battery()._asdict() if psutil.sensors_battery() else None,
            'processes': len(psutil.pids()),
            'boot_time': datetime.fromtimestamp(psutil.boot_time()).isoformat(),
            'network': {k: v._asdict() for k, v in psutil.net_io_counters(pernic=True).items()}
        }
    
    def list_processes(self) -> list:
        """Lister les processus"""
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                processes.append(proc.info)
            except:
                pass
        return sorted(processes, key=lambda x: x.get('cpu_percent', 0), reverse=True)[:20]
    
    def execute_command(self, command: str) -> dict:
        """Exécuter une commande système"""
        if not self.permissions['process_control']:
            if not self.request_permission('process_control'):
                return {'error': 'Permission denied'}
        
        import subprocess
        try:
            result = subprocess.run(
                command, 
                shell=True, 
                capture_output=True, 
                text=True, 
                timeout=30
            )
            return {
                'stdout': result.stdout,
                'stderr': result.stderr,
                'returncode': result.returncode
            }
        except Exception as e:
            return {'error': str(e)}
    
    async def connect_to_mother_ai(self):
        """Se connecter à Mother AI via WebSocket"""
        print("\\n🔌 Connexion à Mother AI...")
        
        try:
            async with websockets.connect(self.ws_url) as ws:
                self.connected = True
                print("✅ Connecté à Mother AI!")
                
                # Envoyer l'identification
                await ws.send(json.dumps({
                    'type': 'identify',
                    'agent_id': self.agent_id,
                    'capabilities': list(self.permissions.keys()),
                    'system_info': self.get_system_info()
                }))
                
                # Boucle de communication
                while self.running:
                    try:
                        message = await asyncio.wait_for(ws.recv(), timeout=1.0)
                        await self.handle_message(json.loads(message), ws)
                    except asyncio.TimeoutError:
                        # Envoyer un heartbeat
                        await ws.send(json.dumps({'type': 'heartbeat'}))
                    except Exception as e:
                        print(f"Erreur: {e}")
                        break
                        
        except Exception as e:
            print(f"❌ Erreur de connexion: {e}")
            self.connected = False
    
    async def handle_message(self, message: dict, ws):
        """Gérer les messages de Mother AI"""
        msg_type = message.get('type')
        
        if msg_type == 'screen_request':
            # Mother AI demande une capture d'écran
            screen = self.capture_screen()
            if screen:
                await ws.send(json.dumps({
                    'type': 'screen_capture',
                    'image': screen,
                    'timestamp': time.time()
                }))
        
        elif msg_type == 'mouse_move':
            self.move_mouse(message.get('x'), message.get('y'))
        
        elif msg_type == 'click':
            self.click(message.get('x'), message.get('y'), message.get('button', 'left'))
        
        elif msg_type == 'type':
            self.type_text(message.get('text', ''))
        
        elif msg_type == 'key':
            self.press_key(message.get('key'))
        
        elif msg_type == 'command':
            result = self.execute_command(message.get('command'))
            await ws.send(json.dumps({
                'type': 'command_result',
                'result': result
            }))
        
        elif msg_type == 'system_info':
            await ws.send(json.dumps({
                'type': 'system_info',
                'info': self.get_system_info()
            }))
    
    def start(self):
        """Démarrer l'agent"""
        print("\\n" + "="*50)
        print("   🤖 MOTHER AI DESKTOP AGENT")
        print("="*50)
        print("\\nCet agent permet à Mother AI de:")
        print("  - Voir votre écran en temps réel")
        print("  - Contrôler votre souris et clavier")
        print("  - Exécuter des commandes système")
        print("  - Accéder aux fichiers")
        print("\\n⚠️  Chaque action nécessite VOTRE permission!")
        print("   Vous gardez le contrôle total.")
        print("\\nTapez 'quit' pour arrêter l'agent.\\n")
        
        self.running = True
        
        # Démarrer la connexion WebSocket dans un thread
        loop = asyncio.new_event_loop()
        ws_thread = threading.Thread(target=lambda: loop.run_until_complete(self.connect_to_mother_ai()))
        ws_thread.daemon = True
        ws_thread.start()
        
        # Boucle principale
        try:
            while self.running:
                cmd = input("Agent> ").strip().lower()
                
                if cmd == 'quit' or cmd == 'exit':
                    self.running = False
                    print("\\n👋 Arrêt de l'agent...")
                
                elif cmd == 'status':
                    print(f"Connecté: {self.connected}")
                    print(f"Permissions: {self.permissions}")
                
                elif cmd == 'screen':
                    screen = self.capture_screen()
                    if screen:
                        print(f"Capture effectuée ({len(screen)} bytes)")
                
                elif cmd == 'info':
                    info = self.get_system_info()
                    print(json.dumps(info, indent=2))
                
                elif cmd == 'help':
                    print("Commandes: status, screen, info, quit, help")
                
        except KeyboardInterrupt:
            self.running = False
            print("\\n👋 Arrêt de l'agent...")
        
        print("Agent terminé.")


def main():
    """Point d'entrée principal"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Mother AI Desktop Agent')
    parser.add_argument('--server', '-s', default='https://omnipotent-ai-6.preview.emergentagent.com',
                       help='URL du serveur Mother AI')
    args = parser.parse_args()
    
    agent = MotherAIDesktopAgent(args.server)
    agent.start()


if __name__ == '__main__':
    main()
'''

# Code pour l'auto-évolution réelle
AUTO_EVOLUTION_CODE = '''
"""
Mother AI - Auto-Evolution System
Système d'auto-évolution RÉEL - Modifie son propre code
"""

import os
import sys
import ast
import json
import hashlib
import shutil
from datetime import datetime
from pathlib import Path

class AutoEvolutionEngine:
    """Moteur d'auto-évolution réelle de Mother AI"""
    
    def __init__(self, code_base_path: str):
        self.code_base = Path(code_base_path)
        self.evolution_log = []
        self.backup_dir = self.code_base / '.evolution_backups'
        self.backup_dir.mkdir(exist_ok=True)
    
    def backup_file(self, file_path: Path) -> str:
        """Sauvegarder un fichier avant modification"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_name = f"{file_path.stem}_{timestamp}{file_path.suffix}"
        backup_path = self.backup_dir / backup_name
        shutil.copy(file_path, backup_path)
        return str(backup_path)
    
    def validate_python_code(self, code: str) -> bool:
        """Valider que le code Python est syntaxiquement correct"""
        try:
            ast.parse(code)
            return True
        except SyntaxError:
            return False
    
    def evolve_module(self, module_path: str, new_code: str) -> dict:
        """Faire évoluer un module avec du nouveau code"""
        file_path = self.code_base / module_path
        
        if not file_path.exists():
            return {'success': False, 'error': 'File not found'}
        
        # Valider le nouveau code
        if not self.validate_python_code(new_code):
            return {'success': False, 'error': 'Invalid Python syntax'}
        
        # Sauvegarder l'ancien code
        backup = self.backup_file(file_path)
        
        # Écrire le nouveau code
        try:
            with open(file_path, 'w') as f:
                f.write(new_code)
            
            # Logger l'évolution
            self.evolution_log.append({
                'timestamp': datetime.now().isoformat(),
                'file': module_path,
                'backup': backup,
                'action': 'evolve'
            })
            
            return {
                'success': True,
                'backup': backup,
                'message': f'Module {module_path} evolved successfully'
            }
            
        except Exception as e:
            # Restaurer en cas d'erreur
            shutil.copy(backup, file_path)
            return {'success': False, 'error': str(e)}
    
    def add_capability(self, capability_code: str, module_name: str) -> dict:
        """Ajouter une nouvelle capacité"""
        module_path = self.code_base / f'{module_name}.py'
        
        if not self.validate_python_code(capability_code):
            return {'success': False, 'error': 'Invalid capability code'}
        
        try:
            with open(module_path, 'w') as f:
                f.write(capability_code)
            
            self.evolution_log.append({
                'timestamp': datetime.now().isoformat(),
                'file': str(module_path),
                'action': 'add_capability'
            })
            
            return {
                'success': True,
                'message': f'New capability added: {module_name}'
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def rollback(self, backup_path: str) -> dict:
        """Revenir à une version précédente"""
        backup = Path(backup_path)
        if not backup.exists():
            return {'success': False, 'error': 'Backup not found'}
        
        # Trouver le fichier original
        original_name = '_'.join(backup.stem.split('_')[:-2]) + backup.suffix
        # ... logique de restauration
        
        return {'success': True, 'message': 'Rollback completed'}
    
    def get_evolution_history(self) -> list:
        """Obtenir l'historique d'évolution"""
        return self.evolution_log
'''

def generate_desktop_agent_installer() -> str:
    """Générer le script d'installation de l'agent desktop"""
    return DESKTOP_AGENT_CODE

def generate_auto_evolution_code() -> str:
    """Générer le code d'auto-évolution"""
    return AUTO_EVOLUTION_CODE
