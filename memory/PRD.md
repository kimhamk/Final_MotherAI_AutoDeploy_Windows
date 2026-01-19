# Mother AI - Central Cognitive Organism

## Original Problem Statement
Création d'un système "Mother AI" - un cerveau artificiel souverain pour piloter, structurer et faire évoluer des écosystèmes complexes avec:
- Univers virtuel d'agents IA autonomes
- Dashboard temps réel
- Interface chat avec GPT-5.2
- Persistance MongoDB
- Gestion projets/sociétés

## Architecture
- **Backend**: FastAPI + MongoDB + WebSocket
- **Frontend**: React + Tailwind CSS + Shadcn UI
- **LLM**: GPT-5.2 via Emergent LLM Key
- **Real-time**: Polling fallback (WebSocket compatible)

## User Personas
1. **Développeur IA**: Supervise et contrôle l'univers d'agents
2. **Stratège**: Utilise Mother AI pour analyse et planification
3. **Chercheur**: Étudie l'évolution des agents

## Core Requirements (Static)
- ✅ Universe Engine avec agents 4D (position, traits, énergie)
- ✅ Reproduction et mutation génétique des agents
- ✅ Dashboard temps réel avec métriques
- ✅ Chat Mother AI avec commandes + LLM
- ✅ Gestion projets et sociétés
- ✅ Logs et historique des événements

## What's Been Implemented (Jan 2026)
- ✅ Backend complet (server.py, models.py, universe_engine.py, mother_ai_engine.py)
- ✅ 15+ API endpoints REST
- ✅ Universe simulation avec 25 agents initiaux
- ✅ Dashboard avec visualisation 2D des agents
- ✅ Chat Mother AI fonctionnel (commandes + GPT-5.2)
- ✅ Pages: Dashboard, Agents, Chat, Projects, Societies, Logs, Settings
- ✅ Design "Electric Void" dark theme futuriste

## Prioritized Backlog
### P0 (Critical) - DONE
- Universe Engine ✅
- Dashboard ✅
- Mother AI Chat ✅

### P1 (High)
- Visualisation 3D avec Three.js/R3F
- Analyse prédictive des agents via LLM
- Worker AI (Gemini 3 Flash) pour tâches rapides

### P2 (Medium)
- Persistance complète des snapshots
- Export/import d'univers
- Notifications en temps réel
- Auditor AI (Claude Sonnet 4.5)

## Next Tasks
1. Ajouter visualisation 3D de l'univers
2. Implémenter l'analyse prédictive des agents
3. Ajouter le Worker AI (Gemini 3 Flash)
4. Améliorer la persistance MongoDB avec replay
