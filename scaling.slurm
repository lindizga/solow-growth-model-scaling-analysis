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
