"""Rule-based recommendation engine.

Given an item's category and condition, decide whether the user should try
to sell it, donate it, or recycle it -- and, for selling, which platforms
fit that category. This is deliberately a simple, readable rule set rather
than a trained model: for a small, well-understood decision space like this
one, explicit rules are easier to reason about, test and explain to a user
than a black-box classifier would be.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from items.models import Category, Condition

SELL_PLATFORMS = {
    Category.CLOTHING: ["Vinted"],
    Category.ELECTRONICS: ["Back Market", "Wallapop"],
    Category.FURNITURE: ["Wallapop"],
    Category.OTHER: ["Wallapop"],
}

DONATION_ORGS = ["Cáritas", "Cruz Roja", "Humana"]


@dataclass
class Recommendation:
    action: str  # "sell", "sell_or_donate", "recycle"
    message: str
    platforms: list = field(default_factory=list)
    recycling_point_id: int | None = None
    recycling_point_name: str | None = None
    recycling_point_distance_km: float | None = None


def build_recommendation(category: str, condition: str, nearest_point=None, distance_km=None) -> Recommendation:
    if condition == Condition.GOOD:
        platforms = SELL_PLATFORMS.get(category, ["Wallapop"])
        return Recommendation(
            action="sell",
            message=(
                f"This item is in good condition -- you could get real value for it. "
                f"Consider listing it on {', '.join(platforms)}."
            ),
            platforms=platforms,
        )

    if condition == Condition.FAIR:
        platforms = SELL_PLATFORMS.get(category, ["Wallapop"])
        return Recommendation(
            action="sell_or_donate",
            message=(
                f"This item shows some wear. You can still try selling it at a lower price on "
                f"{', '.join(platforms)}, or donate it to an organisation such as "
                f"{', '.join(DONATION_ORGS)}."
            ),
            platforms=platforms,
        )

    # POOR condition -> recycle
    if nearest_point is not None:
        return Recommendation(
            action="recycle",
            message=(
                f"This item isn't in a sellable condition. The nearest recycling point that "
                f"accepts {category} is '{nearest_point.name}', about {distance_km} km away."
            ),
            recycling_point_id=nearest_point.id,
            recycling_point_name=nearest_point.name,
            recycling_point_distance_km=distance_km,
        )

    return Recommendation(
        action="recycle",
        message=(
            f"This item isn't in a sellable condition. We couldn't find a nearby recycling "
            f"point for {category} -- try your nearest 'punto limpio'."
        ),
    )
