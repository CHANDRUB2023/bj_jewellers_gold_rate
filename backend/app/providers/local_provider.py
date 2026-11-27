from datetime import datetime, timezone
from decimal import Decimal
from typing import Dict, Any, List

class LocalDealerManager:
    """
    Manages verified dealer rates for major bullion trading centres in Tamil Nadu,
    specifically Chennai Bullion Hub and Coimbatore Gold Bazaar.
    """

    @staticmethod
    def get_supported_markets() -> List[str]:
        return ["Chennai", "Coimbatore", "Madurai", "Salem", "Trichy"]

    @staticmethod
    def create_dealer_entry(
        city: str,
        dealer_name: str,
        metal: str,
        purity: str,
        buy_rate: Decimal,
        sell_rate: Decimal,
        unit: str = "10g",
        quoted_at: datetime = None,
    ) -> Dict[str, Any]:
        return {
            "city": city.strip(),
            "dealer_name": dealer_name.strip(),
            "metal": metal.upper().strip(),
            "purity": purity.strip(),
            "buy_rate": buy_rate,
            "sell_rate": sell_rate,
            "unit": unit,
            "quoted_at": quoted_at or datetime.now(timezone.utc),
            "verified": True,
        }
