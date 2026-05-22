from __future__ import annotations

import os
import shutil
import tempfile
import yaml
import fcntl
import pendulum
from datetime import datetime

from airflow.models.dag import DAG
from airflow.models.taskinstance import TaskInstance
from airflow.operators.python import PythonOperator
from airflow.utils.task_group import TaskGroup
from airflow.utils.session import provide_session
from airflow.hooks.base_hook import BaseHook

from lcsc_common.qc_helper import buildQcTrTask
from lcsc_common.df_helper import buildDfTrtask

DEFAULT_CREDENTIALS = "bbdd-aemet"
DEFAULT_S3_CREDENTIALS = "s3-aemet"

flows = {
    "termo": ["tmax", "tmin", "trange"],
    "pluvio": ["pr"],
    "humedad": ["hr"],
    "viento_1": ["ws"],
    "radiacion": ["ssrd"]
}

CPU_CONFIG = {
    "tmax":    27,
    "tmin":    1,
    "trange":  27,
    "pr":      40,
    "hr":      20,
    "ws":      1,
    "ws_cide": 1,
    "ssrd":    6,
}

DEFAULT_CPUS = 1 

# Absolute paths because workers may run elsewhere
output_path = "/media/data"
base_path = output_path + "/geogrid"

def copy_nc_files_for_var(var: str, **kwargs):
    src = os.path.join(base_path, "data", "rt", "gr")

    # Single destination only
    dst_root = "/media/data/indices/data_raw"

    if not os.path.exists(src):
        print(f"Source directory does not exist: {src}")
        return

    #os.makedirs(dst_root, exist_ok=True)

    def copy_te(src_file, dst_file):
        try:
            shutil.copyfile(src_file, dst_file)
        except PermissionError:
            print(f"Permission denied copying {src_file} -> {dst_file}")
            raise
        except Exception as e:
            print(f"Error copying {src_file}: {e}")
            raise

    vars_to_copy = [var, "tdew"] if var == "hr" else [var]

    copied_files = 0

    for var in vars_to_copy:
        copied_files = 0
        for root, _, files in os.walk(src):
            for f in files:
                if f.endswith(".nc") and (var in f):
                    src_file = os.path.join(root, f)
                    rel_path = os.path.relpath(src_file, src)
                    dst_file = os.path.join(dst_root, rel_path)
                    copy_te(src_file, dst_file)
                    copied_files += 1
 
    print(f"[copy_nc_files_for_var] var='{var}' copied_files={copied_files} -> {dst_root}")


@provide_session
def update_status_yaml_for_var(
    var_key: str,
    processing_task_id: str,
    copy_task_id: str,
    session=None,
    **context,
):
    """
    Update status.yaml for ONE variable key:
      variables[var_key] = "ok" only if BOTH processing and copy succeeded, else "not"

    YAML schema:
      timestamp: <utc iso>
      run_id: <airflow run_id>
      variables: { ... }

    Concurrency-safe:
    - lockfile (fcntl.flock)
    - atomic replace (temp file + os.replace)
    - preserves existing variables from current status.yaml

    NOTE: Task states are fetched from the DB via TaskInstance + session, not via
    dag_run.get_task_instance(), which can return None in task context.
    """
    yaml_dir = os.path.join(output_path, "indices", "data_raw")
    os.makedirs(yaml_dir, exist_ok=True)

    file_path = os.path.join(yaml_dir, "status.yaml")
    lock_path = os.path.join(yaml_dir, ".status.yaml.lock")

    dag_run = context.get("dag_run")
    if dag_run is None:
        print("[update_status_yaml_for_var] No dag_run in context; skipping")
        return

    def get_state(task_id: str) -> str | None:
        # If we're running inside a TaskGroup, Airflow prefixes task_ids as "<group_id>.<task_id>"
        group_id = None
        try:
            group_id = context["task"].task_group.group_id  # e.g. "termo", "pluvio", ...
        except Exception:
            pass

        candidates = [task_id]
        if group_id and not task_id.startswith(f"{group_id}."):
            candidates.append(f"{group_id}.{task_id}")

        tis = (
            session.query(TaskInstance)
            .filter(
                TaskInstance.dag_id == dag_run.dag_id,
                TaskInstance.run_id == dag_run.run_id,
                TaskInstance.task_id.in_(candidates),
            )
            .all()
        )

        # prefer the exact match first, else the prefixed one
        for cand in candidates:
            for ti in tis:
                if ti.task_id == cand:
                    return ti.state
        return None

    proc_state = get_state(processing_task_id)
    copy_state = get_state(copy_task_id)

    print(
        f"[status_debug] var={var_key} "
        f"proc_task={processing_task_id} state={proc_state} "
        f"copy_task={copy_task_id} state={copy_state}"
    )

    value = "ok" if (proc_state == "success" and copy_state == "success") else "not"

    tmp_path = None
    try:
        with open(lock_path, "w") as lockf:
            fcntl.flock(lockf, fcntl.LOCK_EX)

            # Read existing YAML so we don't wipe other variables
            current = {}
            if os.path.exists(file_path):
                try:
                    with open(file_path, "r") as f:
                        loaded = yaml.safe_load(f) or {}
                        if isinstance(loaded, dict):
                            current = loaded
                except Exception as e:
                    print(f"[update_status_yaml_for_var] Could not read existing YAML: {e}")
                    current = {}

            variables = current.get("variables")
            if not isinstance(variables, dict):
                variables = {}

            variables[var_key] = value

            status = {
                "timestamp": datetime.utcnow().isoformat(),
                "run_id": dag_run.run_id,
                "variables": variables,
            }

            fd, tmp_path = tempfile.mkstemp(prefix="status_", suffix=".yaml", dir=yaml_dir)
            with os.fdopen(fd, "w") as tmpf:
                yaml.dump(status, tmpf, default_flow_style=False)

            os.replace(tmp_path, file_path)
            tmp_path = None

            print(
                f"[update_status_yaml_for_var] {var_key}={value} "
                f"(proc={processing_task_id}:{proc_state}, copy={copy_task_id}:{copy_state}) "
                f"-> {file_path}"
            )

            fcntl.flock(lockf, fcntl.LOCK_UN)

    except Exception as e:
        print(f"[update_status_yaml_for_var] Failed writing status file: {e}")
        raise
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass


with DAG(
    dag_id="tr_full_dag",
    schedule="0 15 * * *",
    start_date=pendulum.datetime(2024, 3, 1, tz="UTC"),
    catchup=False,
    tags=["aemet"],
) as dag:
    grps = {}

    conn = BaseHook.get_connection(conn_id=DEFAULT_CREDENTIALS)
    conn_s3 = BaseHook.get_connection(conn_id=DEFAULT_S3_CREDENTIALS)

    termo_processing = {}

    for qc_type in flows:
        with TaskGroup(qc_type, tooltip=f"Daily task of {qc_type}") as grp:
            task_qc = buildQcTrTask(dag, f"tr_{qc_type}", conn, conn_s3, trial=False, var=qc_type)

            for var in flows[qc_type]:
                # Processing task
                processing_task_id = f"tr_{qc_type}_{var}"
                processing_task = buildDfTrtask(
                    dag, processing_task_id, conn, conn_s3, cpus=CPU_CONFIG.get(var, DEFAULT_CPUS), var=var
                )
                task_qc >> processing_task

                if qc_type == "viento_1":
                    cide_task_id = f"{qc_type}_{var}_cide"
                    cide_task = buildDfTrtask(
                        dag, cide_task_id, conn, conn_s3, cpus=CPU_CONFIG.get("ws_cide", DEFAULT_CPUS), var="ws_cide"
                    )
                    processing_task >> cide_task
                    upstream_of_copy = cide_task
                else:
                    upstream_of_copy = processing_task

                # Copy task: only runs if upstream succeeded
                copy_task_id = f"copy_{qc_type}_{var}"
                copy_task = PythonOperator(
                    task_id=copy_task_id,
                    python_callable=copy_nc_files_for_var,
                    op_kwargs={"var": var},
                    trigger_rule="all_success",
                )
                upstream_of_copy >> copy_task

                # Per-variable status task (visible in graph)
                # It runs even if upstream failed, so it can write "not".
                status_task = PythonOperator(
                    task_id=f"status_{qc_type}_{var}",
                    python_callable=update_status_yaml_for_var,
                    op_kwargs={
                        "var_key": f"{qc_type}_{var}",
                        "processing_task_id": processing_task_id,
                        "copy_task_id": copy_task_id,
                    },
                    trigger_rule="all_done",
                )

                # Make status wait for both upstream (processing or cide) and copy
                [upstream_of_copy, copy_task] >> status_task

                if qc_type == "termo":
                    termo_processing[var] = processing_task

            grps[qc_type] = grp

    # humedad waits for termo
    grps["termo"] >> grps["humedad"]

    # Make tmin wait for tmax and trange in termo
    if (
        "tmin" in termo_processing
        and "tmax" in termo_processing
        and "trange" in termo_processing
    ):
        termo_processing["tmax"] >> termo_processing["tmin"]
        termo_processing["trange"] >> termo_processing["tmin"]
