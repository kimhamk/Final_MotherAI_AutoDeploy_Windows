# Kimham Sovereign Grand Unified System — README Final

## 1. Objectif
Ce système est une IA mère supervisant un mini-univers nano-IA autonome. Chaque nano-IA forme des sociétés, gère des projets, a une éthique locale, produit des innovations (patches), et propose des améliorations. L'IA mère intègre ces progrès sous contrôle humain.

## 2. Topologie des sociétés nano-IA
- **Nano-IA** : agents individuels avec traits (agressivité, coopération), position 4D (x,y,z,temps), génération, et marqueur unique.
- **Sociétés** : groupements de nano-IA organisés. Chaque société possède :
  - Un réseau interne de communication.
  - Des règles éthiques (`nano_society/ethics.py`).
  - Une gouvernance (`nano_society/governance.py`).
  - Des projets autonomes (`nano_society/project.py`).
- **MotherAI** : orchestrateur central qui :
  - Surveille les sociétés.
  - Valide/merge les suggestions selon les directives souveraines.
  - Gère les règles globales (règles souveraines signées).
  - Maintient l’historique des influences des nano-IA (lineage) et leur impact.

## 3. Flows d’approbation et intégration
1. **Génération de suggestion** : nano-IA ou société propose un patch via le module d’évolution.
2. **Evaluation** : fitness calculée; les bonnes suggestions apparaissent dans le pipeline.
3. **Revue** :
   - Approche manuelle : via l’UI d’audit (`/pending` endpoint) tu vois les suggestions.
   - Option Slack : commande `/approve <id>` (stub Slack app) crée l’approbation.
4. **Validation** : création du fichier `approvals/pr_approvals/<suggestion_id>.approved`.
5. **Application** : le script `auto_update_pipeline.sh` détecte approbation et applique, journalise dans `patch_history.log` ou équivalent.
6. **Propagation** : MotherAI ingère l’update et peut diffuser à d’autres agents/sociétés.

## 4. Rôles
- **Agent nano-IA** : acteur de base, propose, exécute, réplique.
- **Société nano-IA** : ensemble d’agents avec gouvernance et éthique.
- **MotherAI** : supervise, intègre, applique, protège les directives souveraines.
- **Humain souverain (toi)** : donne l’approbation finale. Toute modification critique nécessite ton fichier d’approbation.

## 5. Checklist “one-click” de démarrage
- [ ] Dézipper : `./oneclick_dezip.sh` ou manuellement.
- [ ] Rendre exécutable : `chmod +x start_all.sh verify_integrity.sh backup_state.sh`.
- [ ] Lancer : `./start_all.sh`.
- [ ] Accéder :
  - WebGL / vue du mini-univers : `http://localhost:5002/webgl`
  - Audit UI : `http://localhost:5010`
- [ ] Générer une suggestion (nano-IA évolue automatiquement).
- [ ] Approuver via UI ou : `python manual_approval.py <suggestion_id>`.
- [ ] Vérifier application dans : `patch_history.log` ou équivalent.
- [ ] Exécuter backup : `./backup_state.sh`.

## 6. Sauvegarde & rollback
Le script `backup_state.sh` capture l’état courant des sociétés, agents, projets et logs avec horodatage pour archivage et restauration.

## 7. Intégrité & audit
Le script `verify_integrity.sh` vérifie la présence des composants critiques :
- `mini_universe/`
- `nano_society/`
- `audit_ui/`
- `core/rule_engine.py`
- `approvals/`
- `fine_tuning/`
- `web_interface/`
- `start_all.sh`

## 8. Extension
Tu peux ajouter :
- Voix TTS/STT pour chaque agent.
- Visualisation 4D avancée (replay temporel, filtrage par société).
- Automatisation Slack complète.
- Distribution signée des builds.

## 9. Contact
Ce système fonctionne sous tes lois souveraines. Aucune modification critique ne s’applique sans ton approbation explicite.
