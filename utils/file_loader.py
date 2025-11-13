import os

def load_points(file_path):
    """
    Returns list of (x, y) floats or empty list if file missing / malformed.
    """
    if not os.path.exists(file_path):
        return []
    points = []
    with open(file_path, "r") as f:
        for i, line in enumerate(f):
            parts = line.strip().split()
            if len(parts) < 2:
                continue
            try:
                x, y = float(parts[0]), float(parts[1])
            except ValueError:
                continue
            points.append((x, y))
    return points

def load_integers(file_path):
    """
    Returns (str_a, str_b) or (None, None) on failure.
    Strips whitespace and leading zeros preserved if present.
    """
    if not os.path.exists(file_path):
        return None, None
    with open(file_path, "r") as f:
        lines = [l.strip() for l in f.readlines() if l.strip()]
    if len(lines) < 2:
        return None, None
    a, b = lines[0], lines[1]
    # sanitize: ensure digits only (strip possible plus sign)
    if not (a.lstrip("+").isdigit() and b.lstrip("+").isdigit()):
        return None, None
    return a.lstrip("+"), b.lstrip("+")
