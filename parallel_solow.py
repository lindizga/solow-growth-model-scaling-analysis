import time
import numpy as np
from multiprocessing import Pool
from solow import simulate_solow, steady_state_capital

PERIODS = 50000


def worker(s):

    capital = simulate_solow(
        savings_rate=s,
        alpha=0.3,
        depreciation=0.05,
        k0=1,
        periods=PERIODS
    )

    steady = steady_state_capital(
        s,
        0.3,
        0.05
    )

    return steady


if __name__ == "__main__":

    rates = np.linspace(
        0.01,
        0.9,
        10000
    )

    start = time.perf_counter()

    with Pool() as pool:
        results = pool.map(
            worker,
            rates
        )

    end = time.perf_counter()

    print(f"Runtime: {end-start:.3f} seconds")
    print(f"Completed {len(results)} simulations")

