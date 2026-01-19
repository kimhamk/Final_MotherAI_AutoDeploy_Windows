
# MotherAI Unified Dashboard with Mini-Universe

## Objectif
Créer un tableau de bord principal (MotherAI) séparé du mini-univers, avec compartiments pour :
- Gestion des nano-agents
- Sociétés et éthiques
- Projets autonomes
- Audit & backup
- Interface de conversation avec MotherAI (commande naturelle)
- Approvals manuels
- Sauvegarde et intégrité

## Démarrage
1. Installer dépendances :
   ```
   python3 -m venv venv
   source venv/bin/activate
   pip install flask
   ```
2. Lancer :
   ```
   python mother_dashboard/app.py
   ```
3. Accéder à : `http://localhost:6000` pour dashboard.
4. Voir mini-univers, créer sociétés, projets, parler à MotherAI.

## Commandes importantes
- Approuver suggestion manuellement :
  ```
  python manual_approval.py <suggestion_id>
  ```
- Sauvegarder état :
  ```
  ./backup_state.sh
  ```
- Vérifier intégrité :
  ```
  ./verify_integrity.sh
  ```

## Exemples de requêtes à MotherAI
- `list agents`
- `show agent init_ab12cd34`
- `modify agent init_ab12cd34 aggressiveness=0.9`
- `create society alpha ethics:protect,cooperate`
- `create project buildAI owner:init_ab12cd34 desc:Research new model`

## Architecture
- `mini_universe`: simulation des nano-IA
- `mother_ai`: moteur de dialogue et commande (MotherAI)
- `mother_dashboard`: interface avec compartiments futuristes
- `nano_society`: modules de gouvernance, éthique, projets
- `approvals/pr_approvals`: contrôle humain des modifications
- `backups`: snapshots d'état

## Note
Le mini-univers fournit innovation et code. MotherAI supervise, intègre, applique via approbation.

