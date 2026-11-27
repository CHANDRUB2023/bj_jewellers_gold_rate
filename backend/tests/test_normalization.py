from decimal import Decimal
from app.services.market_service import TROY_OUNCE_TO_GRAMS

def test_unit_conversion():
    # 1 Troy Ounce must exactly equal 31.1034768 grams as per standard
    assert TROY_OUNCE_TO_GRAMS == Decimal("31.1034768")

    # 100 grams to troy ounces
    toz_val = Decimal("100.0") / TROY_OUNCE_TO_GRAMS
    grams_back = toz_val * TROY_OUNCE_TO_GRAMS
    assert round(grams_back, 4) == Decimal("100.0000")

def test_purity_proportions():
    gold_24k_10g = Decimal("102000.00")
    # 22K (91.6% purity) is exactly (22/24) of 24K
    gold_22k_10g = (gold_24k_10g * Decimal("22") / Decimal("24")).quantize(Decimal("1.00"))
    assert gold_22k_10g == Decimal("93500.00")

    # 18K (75.0% purity) is exactly (18/24) of 24K
    gold_18k_10g = (gold_24k_10g * Decimal("18") / Decimal("24")).quantize(Decimal("1.00"))
    assert gold_18k_10g == Decimal("76500.00")
