
import time
import pyttsx3
try:
    from plyer import notification
except ImportError:
    notification = None

class DealNotifier:
    def __init__(self, finder, threshold=20):
        self.finder = finder
        self.threshold = threshold
        self.last_seen = {}
        self.tts=pyttsx3.init()
        self.tts.setProperty("rate", 150)

    def check_and_notify(self):
        deals = self.finder.fetch_deals()
        for d in deals:
            # deal is object with to_dict or dict
            score = d.score if hasattr(d, 'score') else d.get('score',0)
            if score >= self.threshold:
                key = f"{d.title if hasattr(d,'title') else d.get('title','')}|{d.source if hasattr(d,'source') else d.get('source','')}"
                if self.last_seen.get(key,0) < d.timestamp:
                    self.last_seen[key]=d.timestamp
                    message = f"Bonne affaire: {d.title if hasattr(d,'title') else d.get('title')} sur {d.source if hasattr(d,'source') else d.get('source')}, économie: {d.savings if hasattr(d,'savings') else d.get('savings'):.2f}"
                    if notification:
                        notification.notify(title='Opportunity Alert', message=message, timeout=4)
                    self.tts.say(message)
                    self.tts.runAndWait()
