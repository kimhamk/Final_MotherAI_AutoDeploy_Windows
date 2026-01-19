# Mother AI - Central Cognitive Organism v2.0

## Original Problem Statement
Création d'un système "Mother AI" - un cerveau artificiel souverain pour piloter, structurer et faire évoluer des écosystèmes complexes avec univers virtuel d'agents IA autonomes.

## Architecture Complète
- **Backend**: FastAPI + MongoDB + WebSocket
- **Frontend**: React + Tailwind CSS + Shadcn UI + Three.js
- **LLM**: GPT-5.2 (Core Brain) via Emergent LLM Key
- **Real-time**: Polling + WebSocket fallback

## Phases Implémentées

### PHASE 1 - MÉMOIRE & TEMPS ✅
- ✅ Système de snapshots automatiques (toutes les 50 ticks)
- ✅ Timeline des événements avec importance
- ✅ Système d'époques (epochs) pour segmenter l'histoire
- ✅ Interface Replay avec contrôles (play/pause, vitesse 0.5x-4x)
- ✅ API complète: /memory/snapshots, /memory/timeline, /replay/frame
- ✅ Journal des décisions Mother AI

### PHASE 2 - PERCEPTION AVANCÉE ✅
- ✅ Visualisation 3D temps réel (Three.js + React Three Fiber)
- ✅ Agents comme sphères colorées (couleur=génération, taille=énergie)
- ✅ Connexions de proximité entre agents
- ✅ Grille spatiale 3D avec axes
- ✅ Contrôles caméra (orbit, zoom, auto-rotation)
- ✅ Sélection d'agent interactive

### PHASE 3 - INTELLIGENCE ÉMERGENTE ✅
- ✅ Analyse de population GPT-5.2
- ✅ Détection de patterns comportementaux
- ✅ Prédictions futures (+100 ticks)
- ✅ Génération de rapports complets
- ✅ Interface de questions libres
- ✅ Système d'alertes intelligentes (crash, extinction, stagnation)
- ✅ Mémoire sémantique persistante

### PHASE 4 - ORCHESTRATION MULTI-IA (À implémenter)
- [ ] Worker AI (Gemini 3 Flash) pour tâches rapides
- [ ] LLMRouter pour distribution des tâches
- [ ] Résumés automatiques d'époques
- [ ] Pré-analyse de logs

### PHASE 5 - MÉTA-COGNITION (À implémenter)
- [ ] Comparaison d'époques
- [ ] Auto-rapports périodiques
- [ ] Détection d'anomalies avancée

### PHASE 6 - PILOTAGE SUPÉRIEUR (À implémenter)
- [ ] Panneau de gouvernance
- [ ] Injection d'événements globaux
- [ ] Scénarios d'expérimentation
- [ ] API d'extension

## Pages Frontend (10 pages)
1. Dashboard - Vue d'ensemble + métriques
2. 3D Universe - Visualisation spatiale
3. Agents - Liste et gestion
4. Mother AI Chat - Interface conversationnelle
5. Intelligence - Analyse avancée + alertes
6. Timeline - Replay historique
7. Projects - Gestion de projets
8. Societies - Gestion de sociétés
9. Logs - Journal d'événements
10. Settings - Configuration

## API Endpoints (40+)
- Universe: /api/universe/* (metrics, snapshot, start, stop, reset)
- Agents: /api/agents/* (CRUD)
- Chat: /api/chat/* (send, history)
- Memory: /api/memory/* (snapshots, timeline, epochs)
- Replay: /api/replay/* (range, frame, session)
- Intelligence: /api/intelligence/* (analyze, patterns, predict, report)
- Alerts: /api/alerts/* (list, acknowledge, resolve)
- Projects/Societies: /api/projects/*, /api/societies/*

## Next Tasks
1. Intégrer Gemini 3 Flash comme Worker AI
2. Ajouter Claude Sonnet 4.5 comme Auditor optionnel
3. Implémenter l'auto-rapport périodique
4. Ajouter les scénarios d'expérimentation
5. Créer le panneau de gouvernance avancé
