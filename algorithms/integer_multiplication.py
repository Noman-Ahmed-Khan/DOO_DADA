from dataclasses import dataclass
from typing import List, Optional, Dict, Tuple

@dataclass
class KaratsubaStep:
    x: int
    y: int
    high_x: Optional[int]
    low_x: Optional[int]
    high_y: Optional[int]
    low_y: Optional[int]
    z0: Optional[int]
    z1: Optional[int]
    z2: Optional[int]
    result: Optional[int]
    depth: int
    description: str
    pos: int = 0  # assigned later for visualization

def karatsuba_with_steps(x_in, y_in, depth=0, steps: List[KaratsubaStep]=None, depth_counters: Dict[int,int]=None) -> Tuple[int, List[KaratsubaStep]]:
    """
    Accepts integers or numeric strings. Returns (result, steps).
    Steps include pos (position index at a given depth) assigned deterministically.
    """
    if steps is None:
        steps = []
    if depth_counters is None:
        depth_counters = {}

    # normalize
    x = int(str(x_in).lstrip("+"))
    y = int(str(y_in).lstrip("+"))

    # assign pos for deterministic layout
    pos = depth_counters.get(depth, 0)
    depth_counters[depth] = pos + 1

    # base case
    if x < 10 or y < 10:
        result = x * y
        steps.append(KaratsubaStep(
            x=x, y=y,
            high_x=None, low_x=None,
            high_y=None, low_y=None,
            z0=None, z1=None, z2=None,
            result=result,
            depth=depth,
            description=f"Base case: {x} × {y} = {result}",
            pos=pos
        ))
        return result, steps

    n = max(len(str(x)), len(str(y)))
    half = n // 2

    high_x, low_x = divmod(x, 10**half)
    high_y, low_y = divmod(y, 10**half)

    steps.append(KaratsubaStep(
        x=x, y=y,
        high_x=high_x, low_x=low_x,
        high_y=high_y, low_y=low_y,
        z0=None, z1=None, z2=None,
        result=None,
        depth=depth,
        description=f"Split: {x} = {high_x}×10^{half} + {low_x}, {y} = {high_y}×10^{half} + {low_y}",
        pos=pos
    ))

    # recursive calls
    z0, steps = karatsuba_with_steps(low_x, low_y, depth + 1, steps, depth_counters)
    z1, steps = karatsuba_with_steps(low_x + high_x, low_y + high_y, depth + 1, steps, depth_counters)
    z2, steps = karatsuba_with_steps(high_x, high_y, depth + 1, steps, depth_counters)

    result = (z2 * 10**(2*half)) + ((z1 - z2 - z0) * 10**half) + z0

    steps.append(KaratsubaStep(
        x=x, y=y,
        high_x=high_x, low_x=low_x,
        high_y=high_y, low_y=low_y,
        z0=z0, z1=z1, z2=z2,
        result=result,
        depth=depth,
        description=f"Combine: {result} = ({z2}×10^{2*half}) + ({z1 - z2 - z0}×10^{half}) + {z0}",
        pos=pos
    ))

    return result, steps

def karatsuba(x, y):
    result, _ = karatsuba_with_steps(x, y)
    return result
