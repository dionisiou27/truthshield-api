"""Routing: who looks at an item, an analyst or nobody.

Expected reach     harmful topic   topic unknown   harmless topic
over 50,000        alert           review          archive
from 10,000        review          review          archive
below 10,000       archive         archive         archive

"Unknown" is not "harmless": until somebody names the topic, a person looks.
A suspected campaign is reviewed from 10,000 on, a likely one always. A client
budget can only archive an item whose topic is unknown.
"""
from typing import Dict, Optional
from dataclasses import dataclass

from src.core.config import settings

REVIEW_REACH = 10_000
ALERT_REACH = 50_000
HARMFUL_FROM = 1.5  # harm weight

# A wrong "archive" can hurt people here. The weight of these topics can be
# raised, but neither a client nor an API call can push it below HARMFUL_FROM.
PROTECTED_TOPICS = ("elections", "health", "safety")


def _key(topic: Optional[str]) -> str:
    return (topic or "").strip().lower()


@dataclass
class KPIDecision:
    action: str  # HITL, SEMI_HITL, PREBUNK
    projected_reach_48h: float
    harm_weight: float
    virality_probability: float
    astro_score: Optional[float]  # None = no campaign signals were measured
    cost_per_reach: Optional[float]
    client_max_cpr: Optional[float]
    reasons: Dict[str, str]


class KPIDecider:
    def __init__(self, harm_weights: Optional[Dict[str, float]] = None):
        # Defaults can be tuned; topics to weights
        self.harm_weights = harm_weights or {
            "elections": 3.0,
            "health": 2.0,
            "safety": 2.0,
            "economy": 1.5,
            "reputation": 1.0,
            "meme": 0.5,
        }

    def set_harm_weight(self, topic: str, weight: float) -> None:
        """Raises ValueError when a protected topic would no longer be reviewed."""
        if _key(topic) in PROTECTED_TOPICS and not float(weight) >= HARMFUL_FROM:
            raise ValueError(f"'{_key(topic)}' is always reviewed. Its weight cannot go below {HARMFUL_FROM}.")
        self.harm_weights[_key(topic)] = float(weight)

    def get_harm_weight(self, topic: Optional[str], fallback: Optional[float] = None) -> float:
        weight = float(fallback) if fallback is not None else float(self.harm_weights.get(_key(topic), 1.0))
        if _key(topic) in PROTECTED_TOPICS and not weight > HARMFUL_FROM:
            return HARMFUL_FROM
        return weight

    def estimate_projected_reach_48h(self, views: float, growth_rate_24h: float) -> float:
        # Simple exponential-ish projection: next 48h ~ current * (1 + r)^2
        v = max(0.0, float(views))
        r = max(0.0, float(growth_rate_24h))
        return round(v * (1.0 + r) ** 2, 2)

    def virality_probability(self, growth_rate_24h: float) -> float:
        # Map growth rate to probability 0..1 (cap at 1.0)
        r = max(0.0, float(growth_rate_24h))
        return min(1.0, r / 0.5)  # 50% growth ~ prob 1.0

    def cost_per_reach(self, avg_analyst_seconds: float, salary_rate_per_hour: float, projected_reach: float) -> Optional[float]:
        if projected_reach <= 0:
            return None
        hours = max(0.0, float(avg_analyst_seconds)) / 3600.0
        cost = hours * float(salary_rate_per_hour)
        return round(cost / projected_reach, 6)

    def decide(
        self,
        *,
        views: float,
        growth_rate_24h: float,
        harm_topic: Optional[str] = None,
        harm_weight_override: Optional[float] = None,
        astro_score: Optional[float] = None,
        avg_analyst_seconds: Optional[float] = None,
        salary_rate_per_hour: Optional[float] = None,
        client_max_cpr: Optional[float] = None,
    ) -> KPIDecision:
        projected = self.estimate_projected_reach_48h(views, growth_rate_24h)
        harm_w = self.get_harm_weight(harm_topic, harm_weight_override)
        vir_prob = self.virality_probability(growth_rate_24h)

        harmful = harm_w >= HARMFUL_FROM
        topic_known = harm_weight_override is not None or _key(harm_topic) in self.harm_weights
        astro = astro_score or 0.0
        campaign = astro >= settings.astro_semi_threshold

        # Primary KPI rules, see the table at the top
        action = "PREBUNK"
        reasons = {"primary": "did_not_meet_thresholds"}
        if projected > ALERT_REACH and harmful:
            action = "HITL"
            reasons["primary"] = "projected>50k_and_harm>=1.5"
        elif astro >= settings.astro_alert_threshold:
            action = "HITL"
            reasons["primary"] = "likely_campaign"
        elif projected >= REVIEW_REACH and harmful:
            action = "SEMI_HITL"
            reasons["primary"] = "projected>=10k_and_harm>=1.5"
        elif projected >= REVIEW_REACH and campaign:
            action = "SEMI_HITL"
            reasons["primary"] = "projected>=10k_and_suspected_campaign"
        elif projected >= REVIEW_REACH and not topic_known:
            action = "SEMI_HITL"
            reasons["primary"] = "projected>=10k_and_topic_unknown"

        # Secondary KPI cost-based filter
        cpr = None
        if avg_analyst_seconds is not None and salary_rate_per_hour is not None:
            cpr = self.cost_per_reach(avg_analyst_seconds, salary_rate_per_hour, projected)
            if cpr is not None and client_max_cpr is not None and cpr > client_max_cpr:
                # A budget never decides about harm or a campaign.
                if harmful or campaign:
                    reasons["secondary"] = "cpr_above_client_max_ignored"
                else:
                    reasons["secondary"] = "cpr_above_client_max"
                    action = "PREBUNK"

        return KPIDecision(
            action=action,
            projected_reach_48h=projected,
            harm_weight=harm_w,
            virality_probability=vir_prob,
            astro_score=astro_score,
            cost_per_reach=cpr,
            client_max_cpr=client_max_cpr,
            reasons=reasons,
        )
