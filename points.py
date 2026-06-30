def calculate_points(
    pred_home: int, pred_away: int,
    actual_home: int, actual_away: int,
    is_knockout: bool = False,
    pred_adv=None,
    actual_adv=None,
) -> int:
    """
    Base scoring (90-min result):
      10 pts: exact scoreline
       7 pts: correct outcome + correct goal difference
       5 pts: correct outcome only
       0 pts: wrong outcome

    Knockout bonus:
      +3 pts: correctly predicted the advancing team
    """
    if pred_home == actual_home and pred_away == actual_away:
        base = 10
    elif _outcome(pred_home, pred_away) != _outcome(actual_home, actual_away):
        base = 0
    elif abs(pred_home - pred_away) == abs(actual_home - actual_away):
        base = 7
    else:
        base = 5

    if not is_knockout or actual_adv is None or pred_adv is None:
        return base

    return base + (3 if pred_adv == actual_adv else 0)


def _outcome(home: int, away: int) -> str:
    if home > away:
        return "H"
    if away > home:
        return "A"
    return "D"
