from time import perf_counter
from .binary_search import binary_search

def linear_search(values, target):
    for index, value in enumerate(values):
        if value == target:
            return index
    return -1

def benchmark_searches():
    values = list(range(1, 10001))
    target = 9999

    start = perf_counter()
    linear_search(values, target)
    linear_time = perf_counter() - start

    start = perf_counter()
    binary_search(values, target)
    binary_time = perf_counter() - start

    return (
        f"Dataset size: {len(values)} sorted integers\n"
        f"Linear Search:  {linear_time:.8f} seconds (O(n))\n"
        f"Binary Search:  {binary_time:.8f} seconds (O(log n))\n"
        "Note: timings vary by computer; Big-O describes growth, not exact time."
    )
