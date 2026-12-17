# \projects\ai101\ai101-ticket-triage\scratch_cosine.py

from vectors import dot, norm

def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Compute cosine similarity between two same-length numeric vectors."""
    denom = norm(a) * norm(b)
    if denom == 0:
        return 0.0
    return dot(a, b) / denom

def main() -> None:
    a = [1, 0]
    b = [2, 0]

    dot_val = dot(a, b)
    norm_a = norm(a)
    norm_b = norm(b)
    cos_val = cosine_similarity(a, b)

    print(f"a = {a}, b = {b}")
    print(f"dot(a, b)            = {dot_val}")
    print(f"norm(a)              = {norm_a}")
    print(f"norm(b)              = {norm_b}")
    print(f"cosine_similarity    = {cos_val}")

if __name__ == "__main__":
    main()