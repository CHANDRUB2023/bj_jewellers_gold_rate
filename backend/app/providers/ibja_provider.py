from datetime import date, datetime, timezone
from decimal import Decimal
from typing import List, Dict, Any, Optional

class IbjaBenchmarkManager:
    """
    Manages verified published benchmark rates from the India Bullion and Jewellers Association (IBJA).
    IBJA rates are published daily in two official sessions: AM and PM.
    """

    @staticmethod
    def get_standard_purities() -> List[str]:
        return ["24K (999)", "22K (916)", "18K (750)", "Silver (999)"]

    @staticmethod
    def create_verified_entry(
        rate_date: date,
        session: str,
        metal: str,
        purity: str,
        rate_per_10g: Decimal,
        official_source: str = "IBJA Published Daily Benchmark",
    ) -> Dict[str, Any]:
        session_clean = session.upper().strip()
        if session_clean not in ("AM", "PM"):
            raise ValueError("IBJA session must be 'AM' or 'PM'")

        return {
            "rate_date": rate_date,
            "session": session_clean,
            "metal": metal.upper().strip(),
            "purity": purity.strip(),
            "rate_per_10g": rate_per_10g,
            "official_source": official_source,
            "verified_at": datetime.now(timezone.utc),
        }
