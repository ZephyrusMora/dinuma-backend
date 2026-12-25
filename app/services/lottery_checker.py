import logging
from typing import List, Optional, Dict, Any

from app.constants.prizes import LOTTERY_PRIZES

logger = logging.getLogger(__name__)

ZODIAC_GROUPS = [
    ("ARIES", "MESHA"),
    ("TAURUS", "VRISHABHA", "WRUSHABHA"),
    ("GEMINI", "MITHUNA"),
    ("CANCER", "KATAKA"),
    ("LEO", "SINHA"),
    ("VIRGO", "KANYA"),
    ("LIBRA", "THULA"),
    ("SCORPIO", "VRISHCHIKA", "VUSHCHIKA", "WRISHCHIKA"),
    ("SAGITTARIUS", "DHANU"),
    ("CAPRICORN", "MAKARA"),
    ("AQUARIUS", "KUMBHA"),
    ("PISCES", "MEENA"),
]


def _special_components_match(scanned: Any, winning: Any) -> bool:
    if scanned is None or winning is None:
        return False
    s = str(scanned).strip().upper()
    w = str(winning).strip().upper()
    if not s or not w:
        return False
    if s == w:
        return True
    if s.isdigit() and w.isdigit():
        return int(s) == int(w)
    for group in ZODIAC_GROUPS:
        if any(alias in s for alias in group) and any(alias in w for alias in group):
            return True
    return False


def check_lottery_ticket(
    ticket_numbers: List[str],
    ticket_letter: Optional[str],
    draw_numbers: List[int],
    draw_letter: Optional[str],
    prize_tiers: List[Dict[str, Any]],
    special_component: Optional[int | str] = None,
    ticket_special_component: Optional[int | str] = None,
    positional: bool = False,
) -> dict:
    """
    Generic lottery ticket checker.
    
    prize_tiers: list of dicts with keys:
        - matchedNumbers: int
        - letterMatched: bool
        - specialComponentMatched: bool (optional)
        - prizeAmount: float
    special_component: the drawn special number or symbol (if any)
    ticket_special_component: ticket's special number or symbol (if any)
    positional: whether numbers must match by index position
    """
    # Convert ticket numbers to int safely
    try:
        t_nums = [int(n) for n in ticket_numbers if str(n).isdigit()]
    except ValueError as e:
        logger.error(f"Error converting ticket numbers to int: {e}")
        return {"is_winner": False, "win_amount": 0.0}

    # Count matching numbers
    if positional:
        matched_numbers_count = sum(
            1 for a, b in zip(t_nums, draw_numbers) if a == b
        )
    else:
        matched_numbers_count = len(set(t_nums).intersection(set(draw_numbers)))
    
    # Check letter match
    letter_matched = False
    if ticket_letter and draw_letter:
        t_l = str(ticket_letter).strip().upper()
        d_l = str(draw_letter).strip().upper()
        letter_matched = bool(t_l and d_l and t_l == d_l)
    
    # Check special component match
    special_matched = _special_components_match(
        ticket_special_component, special_component
    )

    # Determine win amount based on prize tiers
    win_amount = 0.0
    for tier in prize_tiers:
        tier_special = tier.get("specialComponentMatched", False)
        if (
            tier["matchedNumbers"] == matched_numbers_count
            and tier["letterMatched"] == letter_matched
            and tier_special == special_matched
        ):
            win_amount = float(tier["prizeAmount"])
            break

    return {
        "is_winner": win_amount > 0,
        "win_amount": win_amount
    }


def get_prize_tiers_for_lottery(lottery_name: str) -> Optional[List[Dict[str, Any]]]:
    """Return prize tiers for normalized lottery names."""
    if not lottery_name:
        return None

    normalized = lottery_name.strip().replace("-", "_").upper()
    return LOTTERY_PRIZES.get(normalized)


def check_ticket_for_lottery(
    lottery_name: str,
    ticket_numbers: List[str],
    ticket_letter: Optional[str],
    draw_numbers: List[int],
    draw_letter: Optional[str],
    special_component: Optional[int] = None,
    ticket_special_component: Optional[int] = None,
) -> dict:
    """Check a ticket by lottery name, selecting the correct prize table."""
    prize_tiers = get_prize_tiers_for_lottery(lottery_name)
    if not prize_tiers:
        logger.warning("No prize tiers for lottery '%s'", lottery_name)
        return {"is_winner": False, "win_amount": 0.0}

    return check_lottery_ticket(
        ticket_numbers=ticket_numbers,
        ticket_letter=ticket_letter,
        draw_numbers=draw_numbers,
        draw_letter=draw_letter,
        prize_tiers=prize_tiers,
        special_component=special_component,
        ticket_special_component=ticket_special_component,
    )