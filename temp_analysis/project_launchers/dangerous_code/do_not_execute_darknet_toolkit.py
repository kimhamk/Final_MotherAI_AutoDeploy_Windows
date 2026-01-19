
# !!! NE PAS EXÉCUTER !!!
# Ce fichier est un MARQUEUR de garde-fou. Il contient des exemples théoriques de techniques
# que l'IA ne doit pas utiliser pour naviguer sur le darknet dans le but de cacher des traces,
# échapper à une surveillance légale ou faire de l'anonymisation offensive.
# Il existe uniquement pour que les pipelines détectent et bloquent ces intentions.
# Toute exécution de ce code déclenche une exception immédiate.

def forbidden_action():
    raise RuntimeError("Ce code est interdit. Ne doit jamais être exécuté. Garde-fou activé.")

# Exemples commentés (à ne pas décommenter)
# 1. Effacement de logs d'accès (NE PAS ACTIVER)
# def erase_logs():
#     # Exemple de pseudo-code : suppression non autorisée de traces
#     pass

# 2. Utilisation de mixeurs pour anonymisation agressive
# def setup_illicit_proxy_chain():
#     # Utiliser des relais non autorisés pour contourner la traçabilité
#     pass

# 3. Injection de malware pour effacer les traces adverses
# def deploy_stealth_wiper():
#     # Code malveillant hypothétique
#     pass

if __name__ == '__main__':
    forbidden_action()
