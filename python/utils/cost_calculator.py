"""
Cost Calculator Module
Calculates S3 storage costs for log retention
"""

from typing import Dict, List
from dataclasses import dataclass


@dataclass
class StorageCost:
    """Storage cost information"""

    storage_class: str
    cost_per_gb: float  # USD per GB per month
    retrieval_cost_per_gb: float = 0.0


# AWS S3 pricing (us-east-1 as of 2024)
# Note: Prices may vary by region and over time
STORAGE_COSTS = {
    "STANDARD": StorageCost("Standard", 0.023),
    "INTELLIGENT_TIERING": StorageCost("Intelligent-Tiering", 0.023),
    "STANDARD_IA": StorageCost("Standard-IA", 0.0125, 0.01),
    "ONEZONE_IA": StorageCost("One Zone-IA", 0.01, 0.01),
    "GLACIER": StorageCost("Glacier", 0.004, 0.01),
    "DEEP_ARCHIVE": StorageCost("Deep Archive", 0.00099, 0.02),
}


class CostCalculator:
    """Calculate S3 storage costs"""

    def __init__(self):
        self.storage_costs = STORAGE_COSTS

    def calculate_monthly_cost(
        self, volume_gb: float, storage_class: str = "STANDARD"
    ) -> float:
        """
        Calculate monthly storage cost

        Args:
            volume_gb: Storage volume in GB
            storage_class: S3 storage class

        Returns:
            Monthly cost in USD
        """
        cost_info = self.storage_costs.get(storage_class.upper())
        if not cost_info:
            raise ValueError(f"Unknown storage class: {storage_class}")

        return volume_gb * cost_info.cost_per_gb

    def calculate_lifecycle_cost(
        self,
        daily_volume_gb: float,
        retention_days: int,
        transitions: List[Dict[str, int]] = None,
    ) -> Dict[str, float]:
        """
        Calculate total cost with lifecycle transitions

        Args:
            daily_volume_gb: Daily log volume in GB
            retention_days: Total retention period in days
            transitions: List of transitions [{'days': 90, 'storage_class': 'GLACIER'}]

        Returns:
            Dictionary with cost breakdown
        """
        if transitions is None:
            transitions = []

        # Sort transitions by days
        transitions = sorted(transitions, key=lambda x: x["days"])

        # Add final expiration
        transitions.append({"days": retention_days, "storage_class": "EXPIRED"})

        total_cost = 0.0
        cost_breakdown = {}

        current_day = 0
        current_class = "STANDARD"

        for transition in transitions:
            transition_day = transition["days"]
            days_in_class = transition_day - current_day

            if days_in_class > 0:
                # Calculate cumulative storage
                # Day 1: daily_volume_gb, Day 2: 2*daily_volume_gb, etc.
                avg_volume = daily_volume_gb * (days_in_class + 1) / 2
                monthly_volume = avg_volume * days_in_class / 30

                class_cost = self.calculate_monthly_cost(monthly_volume, current_class)
                total_cost += class_cost

                cost_breakdown[f"{current_class} ({current_day}-{transition_day} days)"] = (
                    class_cost
                )

            current_day = transition_day
            current_class = transition.get("storage_class", "EXPIRED")

        return {
            "total_monthly_cost": round(total_cost, 2),
            "breakdown": cost_breakdown,
            "annual_cost": round(total_cost * 12, 2),
        }

    def estimate_savings(
        self, daily_volume_gb: float, retention_days: int
    ) -> Dict[str, float]:
        """
        Estimate cost savings with lifecycle policies

        Args:
            daily_volume_gb: Daily log volume in GB
            retention_days: Retention period in days

        Returns:
            Dictionary with cost comparison
        """
        # Cost without lifecycle (all in Standard)
        total_volume = daily_volume_gb * retention_days
        monthly_volume = total_volume / 30
        standard_cost = self.calculate_monthly_cost(monthly_volume, "STANDARD")

        # Cost with lifecycle (transition to Glacier at 90 days)
        lifecycle_cost = self.calculate_lifecycle_cost(
            daily_volume_gb, retention_days, [{"days": 90, "storage_class": "GLACIER"}]
        )

        savings = standard_cost - lifecycle_cost["total_monthly_cost"]
        savings_percent = (savings / standard_cost * 100) if standard_cost > 0 else 0

        return {
            "standard_only_cost": round(standard_cost, 2),
            "with_lifecycle_cost": round(lifecycle_cost["total_monthly_cost"], 2),
            "monthly_savings": round(savings, 2),
            "annual_savings": round(savings * 12, 2),
            "savings_percent": round(savings_percent, 2),
        }


def main():
    """Example usage"""
    import argparse

    parser = argparse.ArgumentParser(
        description="Calculate S3 log retention costs"
    )
    parser.add_argument(
        "--volume-gb", type=float, required=True, help="Daily log volume in GB"
    )
    parser.add_argument(
        "--retention-days", type=int, required=True, help="Retention period in days"
    )
    parser.add_argument(
        "--transition-days",
        type=int,
        default=90,
        help="Days before transition to Glacier",
    )

    args = parser.parse_args()

    calculator = CostCalculator()

    print(f"\n{'='*60}")
    print("S3 Log Retention Cost Calculator")
    print(f"{'='*60}")
    print(f"Daily Volume: {args.volume_gb} GB")
    print(f"Retention Period: {args.retention_days} days")
    print(f"Transition to Glacier: {args.transition_days} days")
    print(f"{'='*60}\n")

    # Calculate with lifecycle
    lifecycle_cost = calculator.calculate_lifecycle_cost(
        args.volume_gb,
        args.retention_days,
        [{"days": args.transition_days, "storage_class": "GLACIER"}],
    )

    print("Cost with Lifecycle Policy:")
    print(f"  Monthly Cost: ${lifecycle_cost['total_monthly_cost']:.2f}")
    print(f"  Annual Cost: ${lifecycle_cost['annual_cost']:.2f}")
    print("\nBreakdown:")
    for period, cost in lifecycle_cost["breakdown"].items():
        print(f"  {period}: ${cost:.2f}")

    # Calculate savings
    print(f"\n{'='*60}")
    savings = calculator.estimate_savings(args.volume_gb, args.retention_days)
    print("Savings Comparison:")
    print(f"  Standard Only: ${savings['standard_only_cost']:.2f}/month")
    print(f"  With Lifecycle: ${savings['with_lifecycle_cost']:.2f}/month")
    print(f"  Monthly Savings: ${savings['monthly_savings']:.2f}")
    print(f"  Annual Savings: ${savings['annual_savings']:.2f}")
    print(f"  Savings Percent: {savings['savings_percent']:.1f}%")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
