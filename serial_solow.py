import time
import numpy as np
from solow import simulate_solow, steady_state_capital

PERIODS = 50000

rates = np.linspace(
    0.01,
    0.9,
    10000
)

start = time.perf_counter()

results = []

for s in rates:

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

    results.append(steady)

end = time.perf_counter()

print(
    f"Runtime: {end-start:.3f} seconds"
)
