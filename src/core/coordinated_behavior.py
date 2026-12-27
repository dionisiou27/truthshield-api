"""Campaign detector: do several accounts act as one?

Fixed rules and weights, no trained model. The weights are the initial spec.
Neither they nor the limits below have been measured on labelled campaigns yet,
so the score tells a person where to look. It never proves a campaign.
"""
import logging
import math
from dataclasses import dataclass
from typing import Dict, List, NamedTuple, Optional

from .config import settings

logger = logging.getLogger(__name__)

# Assumptions, not measurements.
CLEARLY_PRESENT = 0.5       # from here on a sign counts as evidence of its kind
BURST_POSTS_PER_MINUTE = 1  # this pace counts in full
NEW_ACCOUNT_DAYS = 30


@dataclass
class AstroScoreResult:
    score_0_10: Optional[float]  # None = nothing was measured. That is not a 0.
    category_scores: Dict[str, float]
    signals: Dict[str, float]
    notes: List[str]
    signals_measured: int = 0


class Signal(NamedTuple):
    feature: str                  # the weight this signal feeds
    full_at: float = 1.0          # the value at which it counts in full
    in_common: Optional[str] = None  # what the accounts share, if it shows that


# Every signal the detector knows. Signals that measure the same thing feed the
# same feature, and only the strongest of them counts.
SIGNALS: Dict[str, Signal] = {
    # Same content
    "ngram_overlap_ratio": Signal("ngram_overlap_ratio", 1.0, "content"),
    "text_reuse_ratio": Signal("ngram_overlap_ratio", 1.0, "content"),
    "repeated_phrases_ratio": Signal("ngram_overlap_ratio", 1.0, "content"),
    "stylometry_similarity": Signal("ngram_overlap_ratio", 1.0, "content"),
    "recurring_token_signature": Signal("ngram_overlap_ratio", 1.0, "content"),
    "cross_post_clip_count_1h": Signal("cross_post_clip_count_1h", 3.0, "content"),
    "identical_media_ratio": Signal("cross_post_clip_count_1h", 1.0, "content"),
    "overlapping_hashtags_ratio": Signal("overlapping_hashtags_ratio", 1.0, "content"),
    "multilingual_copy_flag": Signal("multilingual_copy_flag", 1.0, "content"),
    # Same time
    "posting_time_sync_score": Signal("posting_time_sync_score", 1.0, "time"),
    "synchronized_posting_ratio": Signal("posting_time_sync_score", 1.0, "time"),
    "burst_posts_in_window": Signal("posting_time_sync_score", 1.0, "time"),
    # Same hands
    "new_accounts_ratio": Signal("fresh_spawn_activity", 1.0, "accounts"),
    "shared_ip_device_flag": Signal("shared_ip_device_flag", 1.0, "accounts"),
    "shared_fingerprint_ratio": Signal("shared_ip_device_flag", 1.0, "accounts"),
    "author_network_density": Signal("reply_cluster_density", 1.0, "accounts"),
    # Same target
    "reply_cluster_density": Signal("reply_cluster_density", 1.0, "target"),
    "reply_stacking_ratio": Signal("reply_cluster_density", 1.0, "target"),
    # Loud, popular, new or careless. One real person can cause all of these.
    "account_age_days": Signal("fresh_spawn_activity"),
    "follower_spike_24h": Signal("follower_spike_24h", 2.0),  # +200 % in 24 h
    "comment_like_over_median_multiplier": Signal("comment_like_over_median_multiplier"),
    "like_view_sigma": Signal("like_view_sigma", 2.0),
    "comment_like_to_view_ratio": Signal("like_view_sigma"),
    "emotional_extrema_sigma": Signal("emotional_extrema_sigma", 2.0),
    "unnatural_punctuation_ratio": Signal("unnatural_punctuation_ratio"),
    "bad_domain_ratio": Signal("bad_domain_ratio"),
}

# These only qualify another signal and are no evidence of their own.
CONTEXT_FIELDS = {"posting_window_minutes", "post_count_30d"}

CATEGORIES = {
    "account_network": ("follower_spike_24h", "fresh_spawn_activity",
                        "overlapping_hashtags_ratio", "cross_post_clip_count_1h"),
    "content": ("ngram_overlap_ratio", "unnatural_punctuation_ratio", "emotional_extrema_sigma"),
    "engagement": ("comment_like_over_median_multiplier", "like_view_sigma"),
    "temporal_network": ("reply_cluster_density", "posting_time_sync_score", "shared_ip_device_flag"),
    "meta": ("bad_domain_ratio", "multilingual_copy_flag"),
}

# Feature, limit, text for the reviewer.
NOTES = (
    ("follower_spike_24h", 1.0, "Follower spike >200% in 24h"),
    ("cross_post_clip_count_1h", 0.7, "Same clip or image across several accounts"),
    ("reply_cluster_density", 0.7, "High reply/retweet cluster density"),
    ("ngram_overlap_ratio", 0.7, "High n-gram overlap across posts"),
    ("overlapping_hashtags_ratio", 0.8, "Overlapping hashtags across accounts"),
    ("posting_time_sync_score", 0.7, "Posts at nearly the same time"),
    ("shared_ip_device_flag", 0.7, "Several accounts share a device or fingerprint"),
)


class CoordinatedBehaviorDetector:
    """Scores 0-10 how much a group of posts looks like a coordinated campaign.

    Popularity is not coordination. A score that would reach the review limit
    needs two different things the accounts have in common (content, time,
    accounts, target), and an alert needs three.
    """

    def __init__(self) -> None:
        # Feature-level weights (initial spec), also the most a feature can add.
        self.feature_weights = {
            # Account / Network
            "follower_spike_24h": 1.0,
            "fresh_spawn_activity": 0.5,
            "overlapping_hashtags_ratio": 0.8,
            "cross_post_clip_count_1h": 1.5,
            # Content
            "ngram_overlap_ratio": 1.2,
            "unnatural_punctuation_ratio": 0.3,
            "emotional_extrema_sigma": 0.4,
            # Network/Temporal
            "reply_cluster_density": 1.5,
            "posting_time_sync_score": 1.0,
            "shared_ip_device_flag": 1.0,
            # Engagement anomalies
            "comment_like_over_median_multiplier": 0.5,
            "like_view_sigma": 0.5,
            # Meta
            "bad_domain_ratio": 0.8,
            "multilingual_copy_flag": 0.7,
        }

    @staticmethod
    def _strength(name: str, given: Dict[str, float]) -> float:
        """How strongly one signal is present, from 0 to 1."""
        value = given[name]
        if name == "account_age_days":
            busy = given.get("post_count_30d", math.inf) > 5
            return float(value < NEW_ACCOUNT_DAYS and busy)
        if name == "comment_like_over_median_multiplier":
            value -= 1.0  # once the usual number of likes is normal
        elif name == "burst_posts_in_window":
            minutes = max(1.0, given.get("posting_window_minutes", 10.0))
            value = value / minutes / BURST_POSTS_PER_MINUTE
        return max(0.0, min(1.0, value / SIGNALS[name].full_at))

    def score(self, signals: Dict[str, Optional[float]]) -> AstroScoreResult:
        given = {name: float(value) for name, value in signals.items()
                 if value is not None and math.isfinite(value)}
        unknown = sorted(set(given) - set(SIGNALS) - CONTEXT_FIELDS)
        if unknown:
            logger.warning("Campaign signals the detector does not know: %s", ", ".join(unknown))

        strength = {name: self._strength(name, given) for name in SIGNALS if name in given}
        features = dict.fromkeys(self.feature_weights, 0.0)
        for name, value in strength.items():
            feature = SIGNALS[name].feature
            features[feature] = max(features[feature], value)

        if not strength:
            return AstroScoreResult(None, {}, given, ["No campaign signal was measured"])

        category_scores = {
            category: round(sum(features[f] for f in members), 3)
            for category, members in CATEGORIES.items()
        }
        notes = [text for feature, limit, text in NOTES if features[feature] >= limit]
        total = sum(self.feature_weights[f] * value for f, value in features.items())
        score = 10.0 * math.tanh(total / 2.0)  # 0 at nothing, flattens towards 10

        in_common = {kind for name, value in strength.items()
                     if value >= CLEARLY_PRESENT and (kind := SIGNALS[name].in_common)}
        limit = self._ceiling(len(in_common))
        if score > limit:
            score = limit
            notes.append("Held back: the accounts have too little in common ({})".format(
                ", ".join(sorted(in_common)) or "nothing"))

        return AstroScoreResult(
            score_0_10=round(score, 2),
            category_scores=category_scores,
            signals={**given, **features},
            notes=notes,
            signals_measured=len(strength),
        )

    @staticmethod
    def _ceiling(kinds_in_common: int) -> float:
        if kinds_in_common < 2:
            return settings.astro_semi_threshold - 0.1
        if kinds_in_common < 3:
            return settings.astro_alert_threshold - 0.1
        return 10.0
