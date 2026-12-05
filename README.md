Solow Growth Model
Overview
This project uses the Solow Growth Model to investigate how savings rates affect long-run capital accumulation and economic growth.

The model computes the steady-state level of capital per worker and compares outcomes under different savings rates.

Files
solow.py - main Python program
tests/test_solow.py - pytest tests
environment.yml - Mamba environment specification
submit.slurm - SLURM batch script
steady_state.csv - sample output
.github/workflows/tests.yml - GitHub Actions workflow
Creating the Environment
mamba env create -f environment.yml
mamba activate /home/lindizga/mamba-envs/solow-model
Running the Program
python solow.py
This generates:

steady_state.csv
Running Tests
pytest -v
Example output:

2 passed
Running on Great Lakes
Submit the batch job:

sbatch submit.slurm
Monitor jobs:

squeue -u lindizga
View accounting information:

sacct -j JOB_ID
Results
The Solow Growth Model predicts that higher savings rates lead to higher steady-state levels of capital per worker.

The simulation results support this prediction, demonstrating the positive relationship between savings and long-run capital accumulation.

AI and External Assistance
This project used Microsoft Copilot to assist with:

Mamba environment setup
Pytest test development
GitHub Actions configuration
Documentation development
Course lectures and Great Lakes documentation were also used as references.
 reproducibility instructions
use multiprocessing pool
step 1 create a scaling slurm with the script :
 #!/bin/bash

#SBATCH --job-name=solow
#SBATCH --account=compfor203f26s001_class
#SBATCH --partition=standard
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=00:20:00
#SBATCH --output=solow-%j.out

module load mamba
source ~/.bashrc
mamba activate solow-model

export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK

python parallel_solow.py
step 2 sbatch the scaling slurm to run the job with 1 core, 2 cores 4 cores, 8 cores, 16 cores by changing the number on line #SBATCH --cpus-per-task=1 for the cores. run the job of each core 3 times to  find the mean runtime.
step 3 use the job run time to find amdahls law 
step 4 is to plot the results using:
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
