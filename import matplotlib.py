import matplotlib.pyplot as plt

cores = [1, 2, 4, 8, 16]
runtime = [256.51, 126.44, 63.45, 31.52, 18.22]
speedup = [1.00, 2.03, 4.04, 8.14, 14.08]
efficiency = [1.00, 1.01, 1.01, 1.02, 0.88]

# Runtime
plt.figure()
plt.plot(cores, runtime, marker='o')
plt.xlabel('Number of Cores')
plt.ylabel('Runtime (s)')
plt.title('Runtime vs Number of Cores')
plt.grid(True)
plt.savefig('runtime_vs_cores.png')

# Speedup
plt.figure()
plt.plot(cores, speedup, marker='o', label='Measured')
plt.plot(cores, cores, '--', label='Ideal')
plt.xlabel('Number of Cores')
plt.ylabel('Speedup')
plt.title('Speedup vs Number of Cores')
plt.legend()
plt.grid(True)
plt.savefig('speedup_vs_cores.png')

# Efficiency
plt.figure()
plt.plot(cores, efficiency, marker='o')
plt.xlabel('Number of Cores')
plt.ylabel('Parallel Efficiency')
plt.title('Efficiency vs Number of Cores')
plt.grid(True)
plt.savefig('efficiency_vs_cores.png')

plt.show()