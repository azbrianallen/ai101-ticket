# \projects\ai101\ai101-ticket-triage\vector_check.py 

import numpy as np

def main() -> None:
    u = np.array([2, 5])
    v = np.array([4, 1])
    p = np.array([6, 8])
    a = np.array([1, 2])
    b = np.array([4, 6])

    print(f"np.dot([2, 5], [4, 1])      = {np.dot(u, v)}")
    print(f"np.linalg.norm([6, 8])    = {np.linalg.norm(p)}")
    print(f"np.linalg.norm(b - a)     = {np.linalg.norm(b - a)}")

if __name__ == "__main__":
    main()

