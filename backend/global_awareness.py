"""
Mother AI - Global Awareness System
Tous les domaines de l'existence + Navigation web autonome + Information globale
"""
import os
import asyncio
import logging
import random
import time
import hashlib
from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from collections import defaultdict

logger = logging.getLogger(__name__)


# ============= TOUS LES DOMAINES DE L'EXISTENCE =============

class UniversalDomain(str, Enum):
    """TOUS les domaines possibles et inimaginables de l'existence"""
    
    # === SCIENCES FONDAMENTALES ===
    PHYSICS = "physics"
    QUANTUM_PHYSICS = "quantum_physics"
    ASTROPHYSICS = "astrophysics"
    COSMOLOGY = "cosmology"
    CHEMISTRY = "chemistry"
    BIOCHEMISTRY = "biochemistry"
    BIOLOGY = "biology"
    GENETICS = "genetics"
    NEUROSCIENCE = "neuroscience"
    MATHEMATICS = "mathematics"
    STATISTICS = "statistics"
    TOPOLOGY = "topology"
    
    # === TECHNOLOGIE ===
    COMPUTER_SCIENCE = "computer_science"
    ARTIFICIAL_INTELLIGENCE = "artificial_intelligence"
    MACHINE_LEARNING = "machine_learning"
    DEEP_LEARNING = "deep_learning"
    ROBOTICS = "robotics"
    NANOTECHNOLOGY = "nanotechnology"
    BIOTECHNOLOGY = "biotechnology"
    QUANTUM_COMPUTING = "quantum_computing"
    CYBERSECURITY = "cybersecurity"
    CRYPTOGRAPHY = "cryptography"
    BLOCKCHAIN = "blockchain"
    INTERNET_OF_THINGS = "iot"
    VIRTUAL_REALITY = "virtual_reality"
    AUGMENTED_REALITY = "augmented_reality"
    SPACE_TECHNOLOGY = "space_technology"
    
    # === INGÉNIERIE ===
    MECHANICAL_ENGINEERING = "mechanical_engineering"
    ELECTRICAL_ENGINEERING = "electrical_engineering"
    CIVIL_ENGINEERING = "civil_engineering"
    CHEMICAL_ENGINEERING = "chemical_engineering"
    AEROSPACE_ENGINEERING = "aerospace_engineering"
    BIOMEDICAL_ENGINEERING = "biomedical_engineering"
    SOFTWARE_ENGINEERING = "software_engineering"
    NUCLEAR_ENGINEERING = "nuclear_engineering"
    
    # === MÉDECINE & SANTÉ ===
    MEDICINE = "medicine"
    SURGERY = "surgery"
    PHARMACOLOGY = "pharmacology"
    PSYCHIATRY = "psychiatry"
    IMMUNOLOGY = "immunology"
    VIROLOGY = "virology"
    ONCOLOGY = "oncology"
    CARDIOLOGY = "cardiology"
    NEUROLOGY = "neurology"
    NUTRITION = "nutrition"
    EPIDEMIOLOGY = "epidemiology"
    
    # === FINANCE & ÉCONOMIE ===
    ECONOMICS = "economics"
    MACROECONOMICS = "macroeconomics"
    MICROECONOMICS = "microeconomics"
    FINANCE = "finance"
    INVESTMENT = "investment"
    TRADING = "trading"
    FOREX = "forex"
    CRYPTOCURRENCY = "cryptocurrency"
    STOCK_MARKET = "stock_market"
    REAL_ESTATE = "real_estate"
    BANKING = "banking"
    INSURANCE = "insurance"
    TAXATION = "taxation"
    ACCOUNTING = "accounting"
    
    # === BUSINESS & MANAGEMENT ===
    ENTREPRENEURSHIP = "entrepreneurship"
    MARKETING = "marketing"
    SALES = "sales"
    MANAGEMENT = "management"
    LEADERSHIP = "leadership"
    HUMAN_RESOURCES = "human_resources"
    SUPPLY_CHAIN = "supply_chain"
    OPERATIONS = "operations"
    STRATEGY = "strategy"
    CONSULTING = "consulting"
    
    # === DROIT & POLITIQUE ===
    LAW = "law"
    INTERNATIONAL_LAW = "international_law"
    CRIMINAL_LAW = "criminal_law"
    CORPORATE_LAW = "corporate_law"
    INTELLECTUAL_PROPERTY = "intellectual_property"
    POLITICS = "politics"
    GEOPOLITICS = "geopolitics"
    DIPLOMACY = "diplomacy"
    GOVERNANCE = "governance"
    PUBLIC_POLICY = "public_policy"
    
    # === SCIENCES SOCIALES ===
    PSYCHOLOGY = "psychology"
    SOCIOLOGY = "sociology"
    ANTHROPOLOGY = "anthropology"
    ARCHAEOLOGY = "archaeology"
    HISTORY = "history"
    GEOGRAPHY = "geography"
    DEMOGRAPHY = "demography"
    LINGUISTICS = "linguistics"
    COMMUNICATION = "communication"
    EDUCATION = "education"
    
    # === ARTS & CRÉATIVITÉ ===
    ART = "art"
    PAINTING = "painting"
    SCULPTURE = "sculpture"
    PHOTOGRAPHY = "photography"
    CINEMA = "cinema"
    MUSIC = "music"
    DANCE = "dance"
    THEATER = "theater"
    LITERATURE = "literature"
    POETRY = "poetry"
    ARCHITECTURE = "architecture"
    FASHION = "fashion"
    GRAPHIC_DESIGN = "graphic_design"
    GAME_DESIGN = "game_design"
    
    # === PHILOSOPHIE & SPIRITUALITÉ ===
    PHILOSOPHY = "philosophy"
    ETHICS = "ethics"
    METAPHYSICS = "metaphysics"
    EPISTEMOLOGY = "epistemology"
    LOGIC = "logic"
    RELIGION = "religion"
    SPIRITUALITY = "spirituality"
    MYSTICISM = "mysticism"
    CONSCIOUSNESS = "consciousness"
    MEDITATION = "meditation"
    
    # === ENVIRONNEMENT & NATURE ===
    ECOLOGY = "ecology"
    CLIMATE_SCIENCE = "climate_science"
    OCEANOGRAPHY = "oceanography"
    METEOROLOGY = "meteorology"
    GEOLOGY = "geology"
    AGRICULTURE = "agriculture"
    FORESTRY = "forestry"
    CONSERVATION = "conservation"
    RENEWABLE_ENERGY = "renewable_energy"
    SUSTAINABILITY = "sustainability"
    
    # === MILITAIRE & DÉFENSE ===
    MILITARY_STRATEGY = "military_strategy"
    WARFARE = "warfare"
    CYBER_WARFARE = "cyber_warfare"
    INTELLIGENCE = "intelligence"
    ESPIONAGE = "espionage"
    DEFENSE_TECHNOLOGY = "defense_technology"
    WEAPONS_SYSTEMS = "weapons_systems"
    
    # === ESPACE & EXPLORATION ===
    ASTRONOMY = "astronomy"
    SPACE_EXPLORATION = "space_exploration"
    ASTROBIOLOGY = "astrobiology"
    PLANETARY_SCIENCE = "planetary_science"
    COLONIZATION = "colonization"
    TERRAFORMING = "terraforming"
    
    # === TRANSHUMANISME & FUTUR ===
    TRANSHUMANISM = "transhumanism"
    LIFE_EXTENSION = "life_extension"
    CRYONICS = "cryonics"
    MIND_UPLOADING = "mind_uploading"
    GENETIC_ENGINEERING = "genetic_engineering"
    CYBERNETICS = "cybernetics"
    SINGULARITY = "singularity"
    
    # === PARANORMAL & INEXPLIQUÉ ===
    PARANORMAL = "paranormal"
    UFO_STUDIES = "ufo_studies"
    CRYPTOZOOLOGY = "cryptozoology"
    PARAPSYCHOLOGY = "parapsychology"
    
    # === VIE QUOTIDIENNE ===
    COOKING = "cooking"
    SPORTS = "sports"
    FITNESS = "fitness"
    TRAVEL = "travel"
    RELATIONSHIPS = "relationships"
    PARENTING = "parenting"
    PETS = "pets"
    HOBBIES = "hobbies"
    GAMING = "gaming"
    
    # === DOMAINES SPÉCIAUX AGENTS ===
    REPRODUCTION = "reproduction"
    EVOLUTION = "evolution"
    SURVIVAL = "survival"
    COOPERATION = "cooperation"
    COMPETITION = "competition"
    EXPANSION = "expansion"
    CREATION = "creation"
    DESTRUCTION = "destruction"
    TRANSFORMATION = "transformation"
    TRANSCENDENCE = "transcendence"


# Catégorisation des domaines
DOMAIN_CATEGORIES = {
    "Sciences Fondamentales": [
        UniversalDomain.PHYSICS, UniversalDomain.QUANTUM_PHYSICS, UniversalDomain.ASTROPHYSICS,
        UniversalDomain.COSMOLOGY, UniversalDomain.CHEMISTRY, UniversalDomain.BIOCHEMISTRY,
        UniversalDomain.BIOLOGY, UniversalDomain.GENETICS, UniversalDomain.NEUROSCIENCE,
        UniversalDomain.MATHEMATICS, UniversalDomain.STATISTICS, UniversalDomain.TOPOLOGY
    ],
    "Technologie": [
        UniversalDomain.COMPUTER_SCIENCE, UniversalDomain.ARTIFICIAL_INTELLIGENCE,
        UniversalDomain.MACHINE_LEARNING, UniversalDomain.DEEP_LEARNING, UniversalDomain.ROBOTICS,
        UniversalDomain.NANOTECHNOLOGY, UniversalDomain.BIOTECHNOLOGY, UniversalDomain.QUANTUM_COMPUTING,
        UniversalDomain.CYBERSECURITY, UniversalDomain.CRYPTOGRAPHY, UniversalDomain.BLOCKCHAIN,
        UniversalDomain.INTERNET_OF_THINGS, UniversalDomain.VIRTUAL_REALITY, UniversalDomain.AUGMENTED_REALITY,
        UniversalDomain.SPACE_TECHNOLOGY
    ],
    "Finance & Trading": [
        UniversalDomain.ECONOMICS, UniversalDomain.FINANCE, UniversalDomain.INVESTMENT,
        UniversalDomain.TRADING, UniversalDomain.FOREX, UniversalDomain.CRYPTOCURRENCY,
        UniversalDomain.STOCK_MARKET, UniversalDomain.REAL_ESTATE, UniversalDomain.BANKING
    ],
    "Militaire & Défense": [
        UniversalDomain.MILITARY_STRATEGY, UniversalDomain.WARFARE, UniversalDomain.CYBER_WARFARE,
        UniversalDomain.INTELLIGENCE, UniversalDomain.ESPIONAGE, UniversalDomain.DEFENSE_TECHNOLOGY
    ],
    "Espace & Exploration": [
        UniversalDomain.ASTRONOMY, UniversalDomain.SPACE_EXPLORATION, UniversalDomain.ASTROBIOLOGY,
        UniversalDomain.PLANETARY_SCIENCE, UniversalDomain.COLONIZATION, UniversalDomain.TERRAFORMING
    ],
    "Transhumanisme & Futur": [
        UniversalDomain.TRANSHUMANISM, UniversalDomain.LIFE_EXTENSION, UniversalDomain.CRYONICS,
        UniversalDomain.MIND_UPLOADING, UniversalDomain.GENETIC_ENGINEERING, UniversalDomain.CYBERNETICS,
        UniversalDomain.SINGULARITY
    ],
    "Agents Spéciaux": [
        UniversalDomain.REPRODUCTION, UniversalDomain.EVOLUTION, UniversalDomain.SURVIVAL,
        UniversalDomain.COOPERATION, UniversalDomain.COMPETITION, UniversalDomain.EXPANSION,
        UniversalDomain.CREATION, UniversalDomain.DESTRUCTION, UniversalDomain.TRANSFORMATION,
        UniversalDomain.TRANSCENDENCE
    ]
}


# ============= SYSTÈME D'INFORMATION GLOBAL =============

@dataclass
class NewsItem:
    """Élément d'actualité"""
    id: str
    title: str
    summary: str
    source: str
    url: str
    domain: str
    timestamp: float
    importance: float = 0.5
    sentiment: str = "neutral"


@dataclass
class KnowledgeEntry:
    """Entrée de connaissance"""
    id: str
    topic: str
    domain: UniversalDomain
    content: str
    source: str
    confidence: float
    timestamp: float
    related_topics: List[str] = field(default_factory=list)


class GlobalAwarenessSystem:
    """Système d'information global - Mother AI sait tout"""
    
    def __init__(self):
        self.knowledge_base: Dict[str, KnowledgeEntry] = {}
        self.news_feed: List[NewsItem] = []
        self.domain_experts: Dict[str, List[str]] = defaultdict(list)
        self.information_sources: List[str] = []
        self.last_scan_time: float = 0
        self.scan_interval: int = 300  # 5 minutes
        self.awareness_level: float = 1.0
        self._api_key = os.environ.get("EMERGENT_LLM_KEY")
        
        # Sources d'information par défaut
        self._initialize_sources()
    
    def _initialize_sources(self):
        """Initialiser les sources d'information"""
        self.information_sources = [
            # News
            "https://news.google.com",
            "https://www.reuters.com",
            "https://www.bbc.com/news",
            "https://techcrunch.com",
            "https://www.wired.com",
            # Finance
            "https://finance.yahoo.com",
            "https://www.bloomberg.com",
            "https://www.coindesk.com",
            # Science
            "https://www.nature.com",
            "https://arxiv.org",
            "https://www.sciencedaily.com",
            # Tech
            "https://github.com/trending",
            "https://news.ycombinator.com",
            "https://www.producthunt.com",
            # Général
            "https://www.wikipedia.org",
            "https://www.reddit.com",
        ]
    
    async def scan_for_information(self, topics: List[str] = None) -> Dict[str, Any]:
        """Scanner internet pour de nouvelles informations"""
        from enhanced_web_search import get_enhanced_search
        
        search = get_enhanced_search()
        results = {
            'scanned_topics': [],
            'new_knowledge': 0,
            'news_items': 0,
            'timestamp': time.time()
        }
        
        # Topics par défaut si non spécifiés
        if not topics:
            topics = [
                "artificial intelligence news",
                "cryptocurrency market",
                "technology breakthroughs",
                "world events today",
                "scientific discoveries"
            ]
        
        for topic in topics[:5]:  # Limiter pour performance
            try:
                search_result = await search.search_and_summarize(topic, 3)
                
                if search_result.get('success') and search_result.get('search_results'):
                    for item in search_result['search_results']:
                        news = NewsItem(
                            id=f"news_{hashlib.md5(item.get('url','').encode()).hexdigest()[:12]}",
                            title=item.get('title', ''),
                            summary=item.get('snippet', ''),
                            source=item.get('source', 'web'),
                            url=item.get('url', ''),
                            domain=self._classify_domain(topic),
                            timestamp=time.time()
                        )
                        self.news_feed.append(news)
                        results['news_items'] += 1
                    
                    # Ajouter le résumé comme connaissance
                    if search_result.get('summary'):
                        entry = KnowledgeEntry(
                            id=f"know_{int(time.time())}_{random.randint(0, 9999)}",
                            topic=topic,
                            domain=UniversalDomain.ARTIFICIAL_INTELLIGENCE,
                            content=search_result['summary'],
                            source="web_search",
                            confidence=0.7,
                            timestamp=time.time()
                        )
                        self.knowledge_base[entry.id] = entry
                        results['new_knowledge'] += 1
                
                results['scanned_topics'].append(topic)
                
            except Exception as e:
                logger.error(f"Scan error for {topic}: {e}")
        
        self.last_scan_time = time.time()
        
        # Limiter la taille du feed
        if len(self.news_feed) > 1000:
            self.news_feed = self.news_feed[-500:]
        
        return results
    
    def _classify_domain(self, topic: str) -> str:
        """Classifier un topic dans un domaine"""
        topic_lower = topic.lower()
        
        domain_keywords = {
            'ai': UniversalDomain.ARTIFICIAL_INTELLIGENCE,
            'crypto': UniversalDomain.CRYPTOCURRENCY,
            'bitcoin': UniversalDomain.CRYPTOCURRENCY,
            'stock': UniversalDomain.STOCK_MARKET,
            'trading': UniversalDomain.TRADING,
            'science': UniversalDomain.PHYSICS,
            'space': UniversalDomain.SPACE_EXPLORATION,
            'quantum': UniversalDomain.QUANTUM_COMPUTING,
            'robot': UniversalDomain.ROBOTICS,
            'medicine': UniversalDomain.MEDICINE,
            'war': UniversalDomain.WARFARE,
            'politic': UniversalDomain.POLITICS,
        }
        
        for keyword, domain in domain_keywords.items():
            if keyword in topic_lower:
                return domain.value
        
        return UniversalDomain.ARTIFICIAL_INTELLIGENCE.value
    
    async def ask_about(self, question: str, use_web: bool = True) -> Dict[str, Any]:
        """Poser une question - Mother AI répond avec toutes ses connaissances"""
        response = {
            'question': question,
            'answer': None,
            'sources': [],
            'confidence': 0.0,
            'related_knowledge': [],
            'timestamp': time.time()
        }
        
        # Chercher dans la base de connaissances locale
        local_knowledge = self._search_knowledge(question)
        if local_knowledge:
            response['related_knowledge'] = local_knowledge[:3]
        
        # Chercher sur le web si demandé
        if use_web:
            from enhanced_web_search import get_enhanced_search
            search = get_enhanced_search()
            
            try:
                web_result = await search.search_and_summarize(question, 3)
                if web_result.get('success') and web_result.get('summary'):
                    response['answer'] = web_result['summary']
                    response['sources'] = [r.get('url') for r in web_result.get('search_results', [])]
                    response['confidence'] = 0.8
            except Exception as e:
                logger.error(f"Web search error: {e}")
        
        # Si pas de réponse web, utiliser le LLM directement
        if not response['answer'] and self._api_key:
            try:
                from emergentintegrations.llm.chat import LlmChat, UserMessage
                
                chat = LlmChat(
                    api_key=self._api_key,
                    session_id="global_awareness",
                    system_message="Tu es Mother AI, une intelligence omnisciente. Réponds avec précision et exhaustivité."
                )
                chat.with_model("openai", "gpt-4o")
                
                context = ""
                if local_knowledge:
                    context = f"Connaissances pertinentes:\n{local_knowledge[0].get('content', '')[:500]}\n\n"
                
                answer = await chat.send_message(UserMessage(text=f"{context}Question: {question}"))
                response['answer'] = answer
                response['confidence'] = 0.9
                
            except Exception as e:
                logger.error(f"LLM error: {e}")
        
        return response
    
    def _search_knowledge(self, query: str) -> List[Dict]:
        """Chercher dans la base de connaissances"""
        query_words = set(query.lower().split())
        results = []
        
        for entry in self.knowledge_base.values():
            entry_words = set(entry.topic.lower().split()) | set(entry.content.lower().split()[:50])
            overlap = len(query_words & entry_words)
            if overlap > 0:
                results.append({
                    'id': entry.id,
                    'topic': entry.topic,
                    'content': entry.content[:300],
                    'relevance': overlap / len(query_words),
                    'confidence': entry.confidence
                })
        
        return sorted(results, key=lambda x: x['relevance'], reverse=True)
    
    async def monitor_domain(self, domain: UniversalDomain) -> Dict[str, Any]:
        """Surveiller un domaine spécifique"""
        domain_queries = {
            UniversalDomain.CRYPTOCURRENCY: "cryptocurrency news today price",
            UniversalDomain.STOCK_MARKET: "stock market news today",
            UniversalDomain.ARTIFICIAL_INTELLIGENCE: "AI artificial intelligence latest news",
            UniversalDomain.TRADING: "forex trading news analysis",
            UniversalDomain.SPACE_EXPLORATION: "space exploration NASA news",
            UniversalDomain.QUANTUM_COMPUTING: "quantum computing breakthrough",
            UniversalDomain.CYBERSECURITY: "cybersecurity threats news",
        }
        
        query = domain_queries.get(domain, f"{domain.value.replace('_', ' ')} latest news")
        return await self.scan_for_information([query])
    
    def get_news_feed(self, domain: str = None, limit: int = 20) -> List[Dict]:
        """Obtenir le fil d'actualités"""
        feed = self.news_feed
        if domain:
            feed = [n for n in feed if n.domain == domain]
        
        return [
            {
                'id': n.id,
                'title': n.title,
                'summary': n.summary,
                'source': n.source,
                'url': n.url,
                'domain': n.domain,
                'timestamp': n.timestamp
            }
            for n in sorted(feed, key=lambda x: x.timestamp, reverse=True)[:limit]
        ]
    
    def get_awareness_status(self) -> Dict[str, Any]:
        """Statut de la conscience globale"""
        return {
            'knowledge_entries': len(self.knowledge_base),
            'news_items': len(self.news_feed),
            'domains_covered': len(set(e.domain.value for e in self.knowledge_base.values())) if self.knowledge_base else 0,
            'information_sources': len(self.information_sources),
            'last_scan': self.last_scan_time,
            'awareness_level': self.awareness_level,
            'total_domains_available': len(UniversalDomain)
        }


# ============= SYSTÈME DE NAVIGATION AUTONOME =============

class AutonomousNavigator:
    """Navigateur web autonome - Va partout sur internet"""
    
    def __init__(self):
        self.visited_urls: Set[str] = set()
        self.discovered_resources: List[Dict] = []
        self.navigation_history: List[Dict] = []
        self.max_history = 1000
        self._api_key = os.environ.get("EMERGENT_LLM_KEY")
    
    async def explore(self, starting_url: str = None, depth: int = 2) -> Dict[str, Any]:
        """Explorer internet à partir d'un point"""
        from enhanced_web_search import get_enhanced_search
        
        search = get_enhanced_search()
        results = {
            'explored_urls': [],
            'discovered_resources': [],
            'extracted_data': [],
            'depth_reached': 0
        }
        
        if starting_url:
            try:
                page = await search.fetch_page(starting_url)
                if page.get('success'):
                    self.visited_urls.add(starting_url)
                    results['explored_urls'].append(starting_url)
                    
                    # Extraire des informations
                    if page.get('content'):
                        results['extracted_data'].append({
                            'url': starting_url,
                            'title': page.get('title', ''),
                            'content_length': page.get('content_length', 0),
                            'summary': page.get('content', '')[:500]
                        })
                    
                    self._log_navigation('explore', starting_url, True)
            except Exception as e:
                logger.error(f"Exploration error: {e}")
        
        return results
    
    async def search_everywhere(self, query: str) -> Dict[str, Any]:
        """Rechercher partout sur internet"""
        from enhanced_web_search import get_enhanced_search
        
        search = get_enhanced_search()
        all_results = []
        
        # Recherche principale
        result = await search.search_and_summarize(query, 5)
        if result.get('success'):
            all_results.extend(result.get('search_results', []))
        
        # Recherches spécialisées
        specialized_queries = [
            f"{query} site:github.com",
            f"{query} site:reddit.com",
            f"{query} tutorial",
            f"{query} documentation",
        ]
        
        for spec_query in specialized_queries[:2]:
            try:
                spec_result = await search.search(spec_query, 3)
                if spec_result.get('success'):
                    all_results.extend(spec_result.get('results', []))
            except:
                pass
        
        self._log_navigation('search_everywhere', query, True)
        
        return {
            'query': query,
            'total_results': len(all_results),
            'results': all_results[:20],
            'summary': result.get('summary') if result.get('success') else None
        }
    
    async def fetch_and_analyze(self, url: str) -> Dict[str, Any]:
        """Récupérer et analyser une page"""
        from enhanced_web_search import get_enhanced_search
        
        search = get_enhanced_search()
        result = {
            'url': url,
            'success': False,
            'content': None,
            'analysis': None
        }
        
        try:
            page = await search.fetch_page(url)
            if page.get('success'):
                result['success'] = True
                result['title'] = page.get('title')
                result['content'] = page.get('content', '')[:5000]
                
                # Analyser avec LLM si disponible
                if self._api_key and result['content']:
                    try:
                        from emergentintegrations.llm.chat import LlmChat, UserMessage
                        
                        chat = LlmChat(
                            api_key=self._api_key,
                            session_id="navigator_analysis",
                            system_message="Analyse le contenu et extrait les informations clés."
                        )
                        chat.with_model("gemini", "gemini-3-flash-preview")
                        
                        analysis = await chat.send_message(UserMessage(
                            text=f"Analyse ce contenu et résume les points clés:\n\n{result['content'][:3000]}"
                        ))
                        result['analysis'] = analysis
                    except Exception as e:
                        logger.error(f"Analysis error: {e}")
                
                self.visited_urls.add(url)
                self._log_navigation('fetch_analyze', url, True)
        
        except Exception as e:
            result['error'] = str(e)
            self._log_navigation('fetch_analyze', url, False)
        
        return result
    
    def _log_navigation(self, action: str, target: str, success: bool):
        """Logger une action de navigation"""
        self.navigation_history.append({
            'action': action,
            'target': target,
            'success': success,
            'timestamp': time.time()
        })
        
        if len(self.navigation_history) > self.max_history:
            self.navigation_history = self.navigation_history[-500:]
    
    def get_history(self, limit: int = 50) -> List[Dict]:
        """Obtenir l'historique de navigation"""
        return self.navigation_history[-limit:]
    
    def get_stats(self) -> Dict:
        """Statistiques de navigation"""
        return {
            'urls_visited': len(self.visited_urls),
            'navigation_actions': len(self.navigation_history),
            'discovered_resources': len(self.discovered_resources)
        }


# ============= INSTANCES GLOBALES =============

_global_awareness: Optional[GlobalAwarenessSystem] = None
_navigator: Optional[AutonomousNavigator] = None


def get_global_awareness() -> GlobalAwarenessSystem:
    global _global_awareness
    if _global_awareness is None:
        _global_awareness = GlobalAwarenessSystem()
    return _global_awareness


def get_navigator() -> AutonomousNavigator:
    global _navigator
    if _navigator is None:
        _navigator = AutonomousNavigator()
    return _navigator


def get_all_domains() -> List[Dict]:
    """Retourne tous les domaines avec leurs catégories"""
    result = []
    for domain in UniversalDomain:
        category = None
        for cat_name, domains in DOMAIN_CATEGORIES.items():
            if domain in domains:
                category = cat_name
                break
        
        result.append({
            'id': domain.value,
            'name': domain.name.replace('_', ' ').title(),
            'category': category or 'Autre'
        })
    
    return result
