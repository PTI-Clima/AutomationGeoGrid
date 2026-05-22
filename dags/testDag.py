"""
blas_benchmark_dag.py

Diagnoses BLAS thread oversubscription in parallel kriging workloads.

Task order:
  1. calibrate      -- single-core probe job; finds n_points/n_pred that take ~5 min each
  2. blas_default   -- 60 jobs × 40 workers, system BLAS threads (expected: slow)
  3. blas_fixed     -- 60 jobs × 40 workers, BLAS threads forced to 1 (expected: fast)
  4. compare        -- prints both timings and a diagnosis

Deploy:
  - Copy this file and blas_krig_benchmark.R to /media/data/geogrid/
  - Trigger manually from the Airflow UI
"""

import os
import re
import pendulum

from airflow.models.dag import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.docker.operators.docker import DockerOperator
from airflow.utils.trigger_rule import TriggerRule
from docker.types import Mount

# --------------------------------------------------------------------------
# Config
# --------------------------------------------------------------------------
BENCHMARK_IMAGE = "lcsc-r-dataflow:latest"
CPUS            = 40
N_JOBS          = 60
TARGET_SECS     = 300    # ~5 min per job
PROBE_POINTS    = 300    # small probe for calibration (fast)
PROBE_PRED      = 150

WORKING_DIR        = "/media/data/geogrid/"
R_SCRIPT_CONTAINER = "/media/data/geogrid/blas_krig_benchmark.R"

data_mount = Mount(
    target="/media/data/geogrid",
    source="/media/data/geogrid",
    type="bind",
)

# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def _parse_calibration(logs) -> dict:
    """Extract n_points and n_pred from calibrate task XCom output."""
    text = "\n".join(str(l) for l in logs) if isinstance(logs, list) else str(logs)
    m = re.search(r"CALIBRATION_RESULT n_points=\s*(\d+)\s+n_pred=\s*(\d+)", text)
    if m:
        return {"n_points": int(m.group(1)), "n_pred": int(m.group(2))}
    raise ValueError(f"Could not parse CALIBRATION_RESULT from logs:\n{text}")


def _parse_elapsed(logs):
    text = "\n".join(str(l) for l in logs) if isinstance(logs, list) else str(logs)
    m = re.search(r"BENCHMARK_ELAPSED\s*:\s*([\d.]+)", text)
    return float(m.group(1)) if m else None


# --------------------------------------------------------------------------
# DAG
# --------------------------------------------------------------------------
with DAG(
    dag_id="blas_benchmark",
    schedule=None,
    start_date=pendulum.datetime(2024, 1, 1, tz="UTC"),
    catchup=False,
    tags=["debug", "benchmark"],
    doc_md="""
## BLAS thread oversubscription benchmark

**Step 1 — calibrate**: runs a small probe job on a single core, then scales
`n_points`/`n_pred` so each job takes ~5 min. Verified with a second single job.

**Step 2 — blas_default**: 60 jobs × 40 workers with system BLAS threads (slow path).

**Step 3 — blas_fixed**: same workload with `OPENBLAS_NUM_THREADS=1` (fast path).

**Step 4 — compare**: prints elapsed times and speedup factor. If speedup > 2x,
BLAS oversubscription is confirmed and the fix is adding the env vars to your
production `DockerOperator`.
""",
) as dag:

    # ------------------------------------------------------------------
    # 1. Calibrate: run on a single core, no snowfall
    # ------------------------------------------------------------------
    calibrate = DockerOperator(
        dag=dag,
        task_id="calibrate",
        image=BENCHMARK_IMAGE,
        command=(
            f"Rscript --vanilla {R_SCRIPT_CONTAINER}"
            f" --mode calibrate"
            f" --target_secs {TARGET_SECS}"
            f" --probe_points {PROBE_POINTS}"
            f" --probe_pred {PROBE_PRED}"
        ),
        mounts=[data_mount],
        working_dir=WORKING_DIR,
        auto_remove="success",
        trigger_rule=TriggerRule.NONE_FAILED,
        user=os.getuid(),
        container_name="benchmark-calibrate",
        environment={
            "OPENBLAS_NUM_THREADS": "1",   # calibration is single-core, keep it clean
            "OMP_NUM_THREADS":      "1",
        },
        xcom_all=True,
    )

    # ------------------------------------------------------------------
    # 2. blas_default: use calibrated sizes, no BLAS override
    # ------------------------------------------------------------------
    def run_blas_default(ti, **kwargs):
        """Parse calibration output, then submit the DockerOperator dynamically."""
        # We can't dynamically change a DockerOperator after DAG parse,
        # so we pass n_points/n_pred via env vars read inside R.
        cal = _parse_calibration(ti.xcom_pull(task_ids="calibrate"))
        ti.xcom_push(key="n_points", value=cal["n_points"])
        ti.xcom_push(key="n_pred",   value=cal["n_pred"])
        print(f"Calibrated: n_points={cal['n_points']} n_pred={cal['n_pred']}")
        print("Calibration stored in XCom — blas_default DockerOperator will pick it up.")

    store_calibration = PythonOperator(
        task_id="store_calibration",
        python_callable=run_blas_default,
        trigger_rule=TriggerRule.NONE_FAILED,
    )

    blas_default = DockerOperator(
        dag=dag,
        task_id="blas_default",
        image=BENCHMARK_IMAGE,
        # n_points and n_pred are templated from XCom
        command=(
            f"Rscript --vanilla {R_SCRIPT_CONTAINER}"
            f" --mode benchmark"
            f" --cpus {CPUS}"
            f" --n_jobs {N_JOBS}"
            " --n_points {{ ti.xcom_pull(task_ids='store_calibration', key='n_points') }}"
            " --n_pred {{ ti.xcom_pull(task_ids='store_calibration', key='n_pred') }}"
            " --blas_threads 0"
        ),
        mounts=[data_mount],
        working_dir=WORKING_DIR,
        auto_remove="success",
        trigger_rule=TriggerRule.NONE_FAILED,
        user=os.getuid(),
        container_name="benchmark-blas-default",
        environment={
            # Intentionally no BLAS overrides — this is the broken baseline
        },
        xcom_all=True,
    )

    # ------------------------------------------------------------------
    # 3. blas_fixed: same sizes, BLAS forced to 1
    # ------------------------------------------------------------------
    blas_fixed = DockerOperator(
        dag=dag,
        task_id="blas_fixed",
        image=BENCHMARK_IMAGE,
        command=(
            f"Rscript --vanilla {R_SCRIPT_CONTAINER}"
            f" --mode benchmark"
            f" --cpus {CPUS}"
            f" --n_jobs {N_JOBS}"
            " --n_points {{ ti.xcom_pull(task_ids='store_calibration', key='n_points') }}"
            " --n_pred {{ ti.xcom_pull(task_ids='store_calibration', key='n_pred') }}"
            " --blas_threads 1"
        ),
        mounts=[data_mount],
        working_dir=WORKING_DIR,
        auto_remove="success",
        trigger_rule=TriggerRule.NONE_FAILED,
        user=os.getuid(),
        container_name="benchmark-blas-fixed",
        environment={
            "OPENBLAS_NUM_THREADS": "1",
            "OMP_NUM_THREADS":      "1",
            "MKL_NUM_THREADS":      "1",
            "BLAS_NUM_THREADS":     "1",
        },
        xcom_all=True,
    )

    # ------------------------------------------------------------------
    # 4. Compare
    # ------------------------------------------------------------------
    def compare_results(ti, **kwargs):
        cal        = _parse_calibration(ti.xcom_pull(task_ids="calibrate"))
        t_default  = _parse_elapsed(ti.xcom_pull(task_ids="blas_default"))
        t_fixed    = _parse_elapsed(ti.xcom_pull(task_ids="blas_fixed"))

        print("=" * 52)
        print("BLAS BENCHMARK RESULTS")
        print("=" * 52)
        print(f"Calibrated job size : n_points={cal['n_points']}  n_pred={cal['n_pred']}")
        print(f"Workers             : {CPUS}")
        print(f"Jobs                : {N_JOBS}")
        print("-" * 52)

        if t_default:
            print(f"BLAS default (system) total : {t_default:.1f} s  ({t_default/60:.1f} min)")
        else:
            print("BLAS default (system) total : PARSE ERROR — check task log")

        if t_fixed:
            print(f"BLAS fixed   (=1)    total : {t_fixed:.1f} s  ({t_fixed/60:.1f} min)")
        else:
            print("BLAS fixed   (=1)    total : PARSE ERROR — check task log")

        if t_default and t_fixed and t_fixed > 0:
            speedup = t_default / t_fixed
            print(f"Speedup                    : {speedup:.1f}x")
            print("-" * 52)
            if speedup > 2:
                print("DIAGNOSIS: BLAS oversubscription CONFIRMED.")
                print("FIX: add to your production DockerOperator environment:")
                print('    "OPENBLAS_NUM_THREADS": "1",')
                print('    "OMP_NUM_THREADS":      "1",')
                print('    "MKL_NUM_THREADS":      "1",')
            elif speedup > 1.3:
                print("DIAGNOSIS: Partial BLAS contention. Fix still recommended.")
            else:
                print("DIAGNOSIS: BLAS is NOT the bottleneck.")
                print("Look elsewhere: CPU throttling, memory pressure, network I/O.")
        print("=" * 52)

    compare = PythonOperator(
        task_id="compare",
        python_callable=compare_results,
        trigger_rule=TriggerRule.ALL_DONE,
    )

    # ------------------------------------------------------------------
    # Dependencies — strictly sequential so tasks don't compete for CPUs
    # ------------------------------------------------------------------
    calibrate >> store_calibration >> blas_default >> blas_fixed >> compare
