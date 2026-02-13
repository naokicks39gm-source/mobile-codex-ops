from __future__ import annotations

from dataclasses import dataclass

from packages.shared.contracts import Plan, SubscriptionStatus


@dataclass(frozen=True)
class PlanLimit:
    monthly_jobs: int
    max_users: int
    storage_gb: int


PLAN_LIMITS: dict[Plan, PlanLimit] = {
    "starter": PlanLimit(monthly_jobs=500, max_users=5, storage_gb=5),
    "business": PlanLimit(monthly_jobs=5000, max_users=50, storage_gb=100),
    "enterprise": PlanLimit(monthly_jobs=100000, max_users=5000, storage_gb=2000),
}


def is_feature_available(subscription_status: SubscriptionStatus) -> bool:
    return subscription_status in {"trialing", "active"}
