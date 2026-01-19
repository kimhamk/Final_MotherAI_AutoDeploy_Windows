
class RevenuePipeline:
    def __init__(self, memory, deal_finder, llm_agent):
        self.memory = memory
        self.deal_finder = deal_finder
        self.llm = llm_agent

    def execute_idea(self, idea):
        # Ideation
        spec_prompt = f"Développe un produit digital basé sur : {idea}. Donne un plan en étapes."
        spec = self.llm.get_response(spec_prompt, {})
        self.memory.add_decision(f"Idea spec: {spec}")
        # Creation
        content_prompt = f"Crée le contenu pour le produit : {idea} selon la spec : {spec}"
        content = self.llm.get_response(content_prompt, {})
        # Listing
        listing_prompt = f"Prépare une page de vente optimisée pour : {idea}"
        listing = self.llm.get_response(listing_prompt, {})
        # Promotion
        campaign_prompt = f"Crée une campagne marketing pour : {idea}"
        campaign = self.llm.get_response(campaign_prompt, {})
        return {
            'spec': spec,
            'content': content,
            'listing': listing,
            'campaign': campaign
        }
