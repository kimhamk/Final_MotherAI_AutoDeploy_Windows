
import requests
import time

class Deal:
    def __init__(self, title: str, source: str, price: float, normal_price: float, url: str, timestamp=None):
        self.title = title
        self.source = source
        self.price = price
        self.normal_price = normal_price
        self.url = url
        self.timestamp = timestamp or time.time()
        self.savings = max(0, normal_price - price)
        self.score = self.compute_score()

    def compute_score(self):
        if self.normal_price <= 0:
            return 0
        savings_ratio = self.savings / self.normal_price
        recency_bonus = 1.0
        return savings_ratio * 100 * recency_bonus

    def to_dict(self):
        return {
            "title": self.title,
            "source": self.source,
            "price": self.price,
            "normal_price": self.normal_price,
            "url": self.url,
            "savings": self.savings,
            "score": self.score,
            "timestamp": self.timestamp,
        }

class DealFinder:
    def __init__(self, sources):
        self.sources = sources

    def fetch_deals(self):
        deals = []
        for src in self.sources:
            try:
                r = requests.get(src["url"], timeout=5)
                data = r.json()
                for item in src["extract"](data):
                    price = float(item.get("price", 0))
                    normal = float(item.get("normal_price", price))
                    deal = Deal(
                        title=item.get("title"),
                        source=src.get("name","unknown"),
                        price=price,
                        normal_price=normal,
                        url=item.get("url",""),
                    )
                    deals.append(deal)
            except Exception:
                continue
        deals.sort(key=lambda d: d.score, reverse=True)
        return deals

    def top_n(self, n=5):
        return [d.to_dict() for d in self.fetch_deals()[:n]]
