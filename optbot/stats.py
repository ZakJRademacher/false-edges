"""The 95% range used by the research: mean R and mean +/- 1.96 standard errors."""
import math

MIN_FOR_RANGE = 10
Z_95 = 1.96


def sample_sd(xs: list[float]) -> float:
    m = sum(xs) / len(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def r_interval(rs: list[float], min_n: int = MIN_FOR_RANGE) -> tuple[float | None, float | None, float | None]:
    """Mean R and its 95% range (mean ± 1.96 sd/√n). The range is None below min_n trades."""
    if not rs:
        return None, None, None
    mean = sum(rs) / len(rs)
    if len(rs) < max(min_n, 2):
        return mean, None, None
    half = Z_95 * sample_sd(rs) / math.sqrt(len(rs))
    return mean, mean - half, mean + half
