
import os
import feedparser
import requests
import time
from datetime import datetime, timedelta
from collections import defaultdict

# Verified source list (RSS / APIs) - can be extended
VERIFIED_SOURCES = [
    {'name':'Reuters', 'type':'rss', 'url':'https://www.reutersagency.com/feed/?best-topics=business&post_type=best'},
    {'name':'Associated Press', 'type':'rss', 'url':'https://apnews.com/hub/business?outputType=xml'},
    {'name':'Bloomberg', 'type':'rss', 'url':'https://www.bloomberg.com/feed/podcast/etf-report.xml'},
    {'name':'FRED Economic Data', 'type':'api', 'url':'https://api.stlouisfed.org/fred/series/observations'},  # requires key
    # Add government press releases, official central bank sites etc.
]

class RealTimeAggregator:
    def __init__(self, memory=None):
        self.memory = memory
        self.last_seen = set()
        self.event_scores = {}  # scoring reliability
        self.source_reliability = {
            'Reuters':0.95,
            'Associated Press':0.93,
            'Bloomberg':0.9
        }

    def fetch(self):
        events = []
        for src in VERIFIED_SOURCES:
            try:
                if src['type']=='rss':
                    d = feedparser.parse(src['url'])
                    for entry in d.entries[:5]:
                        uid = entry.get('id') or entry.get('link')
                        if uid in self.last_seen: continue
                        self.last_seen.add(uid)
                        events.append({
                            'source': src['name'],
                            'title': entry.get('title'),
                            'link': entry.get('link'),
                            'published': entry.get('published'),
                            'summary': entry.get('summary'),
                            'retrieved_at': datetime.utcnow().isoformat()
                        })
                elif src['type']=='api':
                    # stub for FRED or other, requires API key in env
                    # Example: get latest economic indicator
                    params = {'series_id':'GDP','api_key':os.getenv('FRED_API_KEY'),'file_type':'json'}
                    r = requests.get(src['url'], params=params, timeout=5)
                    if r.ok:
                        data = r.json()
                        # Simplified ingestion
                        events.append({
                            'source': 'FRED',
                            'title':'Economic data update',
                            'data': data,
                            'retrieved_at': datetime.utcnow().isoformat()
                        })
            except Exception as e:
                continue
        return events

    def assess_impact(self, event):
        # simplistic impact scoring combining source reliability and recency
        base = self.source_reliability.get(event.get('source'),0.5)
        # recency factor
        impact = base
        return impact

    def run_cycle(self, interval=60):
        while True:
            events = self.fetch()
            for e in events:
                score = self.assess_impact(e)
                if self.memory:
                    self.memory.add_utterance('system', f"Nouvel événement: {e.get('title')} de {e.get('source')} avec score {score}")
            time.sleep(interval)
