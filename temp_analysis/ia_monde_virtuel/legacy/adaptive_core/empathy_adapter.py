
from textblob import TextBlob

def analyze_sentiment(text):
    blob=TextBlob(text)
    return blob.sentiment.polarity  # -1 to 1

def adapt_prompt(base_prompt, user_state):
    # user_state could include sentiment, stress, preference
    sentiment=user_state.get('sentiment',0)
    if sentiment < -0.3:
        # user frustrated -> more supportive
        supporter = "Répond avec empathie, offre une alternative plus simple."
        return base_prompt + "\n" + supporter
    elif sentiment > 0.3:
        booster = "Répond en renforçant leur confiance et propose une expansion."
        return base_prompt + "\n" + booster
    return base_prompt
