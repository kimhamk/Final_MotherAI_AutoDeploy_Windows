
from adaptive_core.emotion_persona import UserProfile
from digital_brain.goal_manager import GoalManager if False else None  # placeholder dependency resolution
from cortex_center.probability_hub import ProbabilityHub

class Prioritizer:
    def __init__(self, user_profile: UserProfile, probability_hub: ProbabilityHub):
        self.user_profile = user_profile
        self.probability_hub = probability_hub

    def score_goal(self, goal: dict):
        # goal expected to have fields: ambition_level, origin, status
        ambition = goal.get('ambition_level', 0.5)
        # belief of hypothesis if tied to a hypothesis name in origin
        belief = 0.5
        if 'hypothesis:' in goal.get('origin',''):
            h = goal['origin'].split('hypothesis:')[-1]
            belief = self.probability_hub.get_belief(h) or belief
        # emotion factor: derive from user profile (simplified)
        latest_emotion = self.user_profile.data.get("emotion_history", [])
        emotion_factor = 1.0
        if latest_emotion:
            last = latest_emotion[-1]
            # if stressed reduce aggression
            if last.get("emotion") == "stressed":
                emotion_factor = 0.8
        # Combine with placeholder opportunity_score (could come from opportunity engine)
        opportunity_score = goal.get('opportunity_score',1.0)
        # Weighted combination
        score = 0.4 * ambition + 0.3 * belief + 0.2 * opportunity_score + 0.1 * emotion_factor
        return score
