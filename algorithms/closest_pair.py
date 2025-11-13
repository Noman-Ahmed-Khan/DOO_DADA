import math
from dataclasses import dataclass
from typing import List, Tuple, Optional

@dataclass
class ClosestPairStep:
    points: List[Tuple[float, float]]
    current_subset: List[Tuple[float, float]]
    split_x: Optional[float]
    strip_points: Optional[List[Tuple[float, float]]]
    best_pair: Optional[Tuple[Tuple[float, float], Tuple[float, float]]]
    best_distance: float
    depth: int
    description: str

def distance(p1, p2):
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])

def brute_force(points, depth, steps):
    min_dist = float("inf")
    pair = None
    n = len(points)
    for i in range(n):
        for j in range(i+1, n):
            d = distance(points[i], points[j])
            if d < min_dist:
                min_dist = d
                pair = (points[i], points[j])

    steps.append(ClosestPairStep(
        points=list(points),
        current_subset=list(points),
        split_x=None,
        strip_points=None,
        best_pair=pair,
        best_distance=min_dist,
        depth=depth,
        description=f"Brute force comparison of {n} points"
    ))
    return pair, min_dist

def closest_split_pair(px, py, delta, best_pair, depth, steps):
    if not px:
        return best_pair, delta
    ln_x = px[len(px)//2][0]
    s_y = [p for p in py if ln_x - delta <= p[0] <= ln_x + delta]

    steps.append(ClosestPairStep(
        points=py.copy(),
        current_subset=px.copy(),
        split_x=ln_x,
        strip_points=s_y.copy(),
        best_pair=best_pair,
        best_distance=delta,
        depth=depth,
        description=f"Checking strip of width {delta:.4f} around x={ln_x:.4f}"
    ))

    best = delta
    for i in range(len(s_y)):
        for j in range(i+1, min(i+7, len(s_y))):
            p, q = s_y[i], s_y[j]
            dst = distance(p, q)
            if dst < best:
                best = dst
                best_pair = (p, q)
                steps.append(ClosestPairStep(
                    points=py.copy(),
                    current_subset=s_y.copy(),
                    split_x=ln_x,
                    strip_points=s_y.copy(),
                    best_pair=best_pair,
                    best_distance=dst,
                    depth=depth,
                    description=f"Found better pair in strip with distance {dst:.4f}"
                ))
    return best_pair, best

def closest_pair_rec(px, py, depth, steps):
    """
    px: points sorted by x
    py: points sorted by y
    returns ((p,q), distance)
    """
    steps.append(ClosestPairStep(
        points=px.copy(),
        current_subset=px.copy(),
        split_x=None,
        strip_points=None,
        best_pair=None,
        best_distance=float('inf'),
        depth=depth,
        description=f"Processing subset of {len(px)} points at depth {depth}"
    ))

    n = len(px)
    if n <= 3:
        pair, dist = brute_force(px, depth + 1, steps)
        return (pair, dist)

    mid = n // 2
    Qx = px[:mid]
    Rx = px[mid:]
    midpoint = px[mid][0]

    Qy = [p for p in py if p[0] <= midpoint]
    Ry = [p for p in py if p[0] > midpoint]

    (p1q1, dist1) = closest_pair_rec(Qx, Qy, depth + 1, steps)
    (p2q2, dist2) = closest_pair_rec(Rx, Ry, depth + 1, steps)

    if dist1 <= dist2:
        d = dist1
        mn = p1q1
    else:
        d = dist2
        mn = p2q2

    (p3q3, dist3) = closest_split_pair(px, py, d, mn, depth + 1, steps)

    if d <= dist3:
        result = (mn, d)
    else:
        result = (p3q3, dist3)

    steps.append(ClosestPairStep(
        points=px.copy(),
        current_subset=px.copy(),
        split_x=midpoint,
        strip_points=None,
        best_pair=result[0],
        best_distance=result[1],
        depth=depth,
        description=f"Combined results at depth {depth}, best distance: {result[1]:.4f}"
    ))
    return result

def closest_pair(points):
    steps = []
    if not points:
        return (None, None), float("inf"), steps
    px = sorted(points, key=lambda x: x[0])
    py = sorted(points, key=lambda x: x[1])
    result = closest_pair_rec(px, py, 0, steps)
    # result is ((p1,p2), dist)
    return result[0], result[1], steps
