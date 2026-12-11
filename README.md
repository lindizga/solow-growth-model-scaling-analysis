# Solow Growth Model: CPU Scaling Study

## Project question

This project evaluates how the savings rate changes capital accumulation in the Solow growth model and uses a parameter sweep to study CPU parallel scaling. For each of 10,000 savings rates between 0.01 and 0.90, the program simulates 50,000 periods with capital per worker evolving as

\[
k_{t+1}=s k_t^{\alpha}+(1-\delta)k_t,
\]

where the parameter values are \(\alpha=0.3\), \(\delta=0.05\), and initial capital is \(k_0=1\). The analytical steady-state value is also calculated as \(k^*=(s/\delta)^{1/(1-\alpha)}\). The serial and multiprocessing programs perform the same sweep and return the same pair of values for each savings rate (simulated final capital and analytical steady state).

## Repository contents

| File | Purpose |
|---|---|
| `solow.py` | Solow simulation and analytical steady-state functions. |
| `serial_solow.py` | One-process baseline for the parameter sweep. |
| `parallel_solow.py` | Multiprocessing implementation; worker count comes from `SLURM_CPUS_PER_TASK`. |
| `scaling.slurm` | SLURM batch job used for each multiprocessing scaling run. |
| `serial.slurm` | Dedicated one-CPU SLURM job for the true serial baseline. |
| `submit_scaling.sh` | Submits three repeats for each of 1, 2, 4, 8, and 16 CPUs. |
| `scaling_timings.csv` | The 15 timing measurements transcribed from the supplied scaling-results workbook. |
| `plot_results.py` | Calculates summary statistics, speedup, efficiency, and Amdahl predictions; writes three plots and `scaling_summary.csv`. |
| `runtime_vs_cores.png` | Mean runtime with one-standard-deviation error bars. |
| `speedup_vs_cores.png` | Measured, ideal, and Amdahl-predicted speedup. |
| `efficiency_vs_cores.png` | Parallel efficiency, with timing-variability error bars. |
| `test_solow.py` | Unit tests for the model functions. |
| `environment.yml` | Conda/Mamba environment definition. |

## Environment

On Great Lakes, load and activate the project environment (adjust the environment name/path to match the one created on your account):

```bash
module load mamba
source ~/.bashrc
mamba env create -f environment.yml
mamba activate solow-model
```

The environment needs Python, NumPy, Matplotlib, pandas, and pytest as applicable to the scripts and tests.

## Run locally for code checks

The following commands are useful for checking the model and plots. They are not substitutes for the required Great Lakes SLURM measurements.

```bash
python -m pytest -v
python serial_solow.py
SLURM_CPUS_PER_TASK=4 python parallel_solow.py
python plot_results.py
```

The serial and parallel programs print elapsed wall-clock time measured with `time.perf_counter()`. They also print the maximum absolute difference between the simulated endpoint and the analytical steady-state value. The serial and parallel implementations use the same recurrence, parameter grid, and number of periods; the parallel worker returns the same per-case outputs as the serial loop.

## Run the scaling study on Great Lakes

All measurements used for the assignment must be submitted as SLURM batch jobs, not run on a login node.

1. Check that `--account` and `--partition` in `scaling.slurm` match the allocation and partition available to you.
2. From the repository directory, submit the 15 jobs:

   ```bash
   chmod +x submit_scaling.sh
   ./submit_scaling.sh
   ```

   The submission script requests 1, 2, 4, 8, and 16 CPUs per task, with three independent jobs at each count. The command-line `sbatch --cpus-per-task` value overrides the default in `scaling.slurm`. Submit the true serial baseline separately, also as a batch job, using `sbatch serial.slurm`.
3. Monitor jobs and inspect output:

   ```bash
   squeue -u "$USER"
   ls logs/
   ```
4. For every job ID, collect scheduler accounting after it finishes:

   ```bash
   sacct -j JOB_ID --format=JobID,JobName,AllocCPUS,Elapsed,TotalCPU,MaxRSS,State
   seff JOB_ID
   ```
5. Keep the job IDs and accounting output in the repository (for example, under `logs/`). Do not replace the timing CSV with new values until you have transcribed the actual measurements and retained the raw job output.

`scaling.slurm` sets `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, and `NUMEXPR_NUM_THREADS` to the allocated CPU count. `parallel_solow.py` creates exactly that many worker processes. This prevents the process pool from silently using every CPU visible on the node and helps avoid nested numerical-library threading.

The batch script requests one node because this is a shared-memory multiprocessing program; all worker processes run on that node. It requests 4 GB of memory and 20 minutes as initial resource estimates. Check actual `MaxRSS` and elapsed times from `sacct`/`seff`, then adjust requests if the measurements justify it. No data staging to `/tmp` is required by this program because it generates its input sweep in memory and does not read a large input dataset.

## Timing analysis and plots

`scaling_timings.csv` contains three raw wall-clock measurements per core count from the provided workbook. `plot_results.py` calculates the mean, sample standard deviation, range, speedup, and efficiency from those raw measurements, then saves:

- `runtime_vs_cores.png`
- `speedup_vs_cores.png`
- `efficiency_vs_cores.png`
- `scaling_summary.csv`

Run:

```bash
python plot_results.py
```

Definitions:

\[
S(p)=\frac{T(1)}{T(p)},\qquad E(p)=\frac{S(p)}{p}.
\]

The script uses the mean 1-process runtime as \(T(1)\). Values of efficiency slightly above 1 can occur from run-to-run variability, cache effects, or other shared-system effects; they are not evidence of physically greater-than-linear processor capacity. Report the measured values and discuss the variation rather than silently capping efficiency at 1.

## Amdahl's Law: interpretation and limitation

Amdahl's Law is

\[
S(p)=\frac{1}{(1-P)+P/p},
\]

where \(P\) is the parallelizable fraction. The current plot script estimates \(P\) by algebraically inverting the measured speedup at the largest tested process count. This makes the Amdahl curve an empirical fit to that one measurement, not an independent prediction. With the rounded workbook speedup of 14.08 at 16 processes, this gives approximately \(P=0.9909\), and the corresponding theoretical limit is approximately 110.

**Important assignment gap:** the assignment specifically asks that \(P\) be estimated from measured serial-section timings. The archived project does not contain separate timed serial-section measurements, so this estimate does not yet satisfy that requirement. To complete it, instrument the serial program to time the portions that will and will not be parallelized, calculate \(P=T_{parallelizable}/T_{total}\), and update the Amdahl curve using that section-based estimate. Then compare the independent prediction with measured speedups. Do not describe the fitted value as a section-timing measurement.

## CPU-bound or memory-bound discussion

The workload repeatedly evaluates a floating-point recurrence over 50,000 periods for 10,000 independent parameter values. It performs arithmetic at each time step and retains one capital trajectory at a time per worker, so the algorithm has substantial computation relative to the small input/output data. This makes it reasonable to hypothesize that it is compute-bound. However, the archived workbook contains runtimes only; it does not include `seff`, `sacct` CPU utilization, or `MaxRSS` records. Therefore, a definitive classification still needs supporting scheduler evidence. Include `TotalCPU`, `Elapsed`, and `MaxRSS` from the actual Great Lakes jobs and discuss whether scaling flattens as process count increases.

## Current measured results

The current workbook records these mean runtimes (seconds), rounded to two decimals:

| Processes | Mean runtime (s) | Speedup | Efficiency |
|---:|---:|---:|---:|
| 1 | 256.51 | 1.00 | 1.00 |
| 2 | 126.44 | 2.03 | 1.01 |
| 4 | 63.45 | 4.04 | 1.01 |
| 8 | 31.52 | 8.14 | 1.02 |
| 16 | 18.22 | 14.08 | 0.88 |

These are the measurements supplied in the workbook, not newly executed jobs in this revision. The 16-process result is slower than ideal linear scaling. The 2-, 4-, and 8-process efficiencies are slightly above 1, which should be interpreted in light of the measured run-to-run spread.

## Reproducibility and submission checklist

- [ ] Verify the account and partition in `scaling.slurm`.
- [ ] Run the serial baseline and confirm the same calculation is used by the parallel program.
- [ ] Submit all core-count/repeat configurations with `submit_scaling.sh`.
- [ ] Save job IDs, `.out`/`.err` files, and `sacct`/`seff` records in `logs/`.
- [ ] Update `scaling_timings.csv` with the final measurements from the submitted jobs.
- [ ] Rerun `python plot_results.py` and commit the regenerated plots.
- [ ] Complete the section-timing Amdahl estimate and evidence-based CPU/memory discussion.
- [ ] Run `python -m pytest -v`.
- [ ] Commit source, scripts, raw data, plots, and report; do not commit environment-specific caches or temporary files.

## AI assistance

Document the assistance actually used on this project and review every generated or edited line so you can explain the model, parallelization, SLURM resource requests, timing calculations, and plots. This README describes the implementation and its remaining analysis gaps; it does not replace understanding or verifying the code.
