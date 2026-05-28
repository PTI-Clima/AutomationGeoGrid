# AutomationGeoGrid — Full Documentation

## 1. Overview

AutomationGeoGrid orchestrates the first stage of the PTI+ Clima data pipeline: it takes raw AEMET meteorological station observations, applies quality control, and then runs the full data_flow pipeline (gap-filling, homogenisation, and gridding) to produce daily NetCDF grids. These grids are deposited on a shared filesystem for consumption by [AutomationIndices](https://github.com/lcsc/AutomationIndices).

All computation is performed inside the `lcsc-r-dataflow:latest` Docker image, which packages the [data_flow](https://github.com/lcsc/data_flow) and [quality_control](https://github.com/lcsc/quality_control) R repositories. Airflow is responsible only for scheduling, parallelism, dependency ordering, and status reporting.

### Position in the pipeline

```
AEMET observations
        │
  [AutomationGeoGrid]   ← this repo (15:00 UTC)
        │   quality_control → data_flow
        │
  /media/data/indices/data_raw/   + status.yaml
        │
  [AutomationIndices]             (16:00 UTC)
        │
  [AutomationWebArtifacts]        (17:00 UTC)
```

---

## 2. Infrastructure

All three Automation repos share the same infrastructure pattern: Apache Airflow 2.10.2 with CeleryExecutor, backed by PostgreSQL 13 and Redis, plus a companion nginx container for static file browsing.

### Services (docker-compose.yaml)

| Service | Image | Port | Role |
|---------|-------|------|------|
| `airflow-webserver` | apache/airflow-git:2.10.2-python3.9 | 8080 | Airflow UI |
| `airflow-scheduler` | same | — | DAG scheduling |
| `airflow-worker` | same | — | Task execution (Celery) |
| `airflow-triggerer` | same | — | Deferred operator support |
| `postgres` | postgres:13 | 5432 | Airflow metadata DB |
| `redis` | redis:latest | 6379 | Celery broker |
| `web-server` | nginx:alpine | 8081 | Static file browser |

### Environment variables

| Variable | Description |
|----------|-------------|
| `AIRFLOW_UID` | UID to run Airflow containers under |
| `AIRFLOW_PROJ_DIR` | Path to this repo checkout (logs, plugins, libs) |
| `REPO_FILES` | Path to the repo's `dags/` directory |
| `MEDIA_FILES` | Root data directory (default: `/media/data`) |
| `DOCKER_GID` | GID of the `docker` group on the host |

### Shared volume mounts

All containers bind-mount the four shared data directories:

| Host path | Container path | Contents |
|-----------|----------------|----------|
| `$MEDIA_FILES/geogrid` | `/media/data/geogrid/` | Geogrid data (raw, processed, output) |
| `$MEDIA_FILES/qualitycontrol` | `/media/data/qualitycontrol/` | QC data |
| `$MEDIA_FILES/indices` | `/media/data/indices/` | Consumed by AutomationIndices |
| `$MEDIA_FILES/webartifacts` | `/media/data/webartifacts/` | Consumed by AutomationWebArtifacts |

The nginx `web-server` exposes `/media/data/geogrid/` and `/media/data/qualitycontrol/` for browsing at port 8081.

### Docker image used

`lcsc-r-dataflow:latest` — built from `docker/airflow-git` inside this repo. Contains R, the `data_flow` package, and the `quality_control` package.

### DockerOperator environment variables

Every container launched by a DockerOperator receives these environment variables (set in `dags/docker_operator.env` and `df_helper.py`):

| Variable | Source |
|----------|--------|
| `BBDD_HOST`, `BBDD_PORT`, `BBDD_USER`, `BBDD_PASSWORD`, `BBDD_DB_NAME` | `bbdd-aemet` Airflow connection |
| `S3_BUCKET`, `S3_ENDPOINT`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY` | `s3-aemet` Airflow connection |
| `OPENBLAS_NUM_THREADS`, `OMP_NUM_THREADS`, `MKL_NUM_THREADS`, `BLAS_NUM_THREADS` | Hardcoded to `1` (prevent threading collisions inside R) |
| `MC_CORES` | Per-variable CPU count from `CPU_CONFIG` |

---

## 3. DAGs

### 3.1 `tr_full_dag` — daily production run

**Schedule**: `0 15 * * *` (15:00 UTC)  
**File**: `dags/DailyDag.py`

The production DAG runs every day, processing all 7 meteorological variables across 5 groups in order. It is the only DAG that runs automatically; all others require manual triggering.

#### Variable groups

```python
flows = {
    "termo":    ["tmax", "tmin", "trange"],
    "pluvio":   ["pr"],
    "humedad":  ["hr"],
    "viento_1": ["ws"],
    "radiacion":["ssrd"]
}
```

#### Task structure per group

For each group, a `TaskGroup` is created containing:

1. **QC task** (`buildQcTrTask`): DockerOperator running quality control for the group  
2. **Per-variable tasks**, for each variable in the group:
   - **Processing task** (`buildDfTrtask`): DockerOperator running the full data_flow pipeline  
     Command: `Rscript --vanilla ./R/main.R <var> -c <cpus>`  
     For `viento_1` only: an additional `ws_cide` processing task runs after `ws`
   - **Copy task** (`copy_nc_files_for_var`): copies output `.nc` files from `/media/data/geogrid/data/rt/gr/` to `/media/data/indices/data_raw/`; also copies `tdew` when processing `hr`
   - **Status task** (`update_status_yaml_for_var`): writes `status.yaml` at `/media/data/indices/data_raw/status.yaml` recording `"ok"` or `"not"` for this variable; concurrency-safe via `fcntl.flock` + atomic `os.replace`

Task ordering within a group:
```
QC → processing [→ ws_cide] → copy → status
                              ↑
                     (status also waits for both processing and copy)
```

#### Cross-group dependencies

- `humedad` group waits for `termo` group to complete
- Within `termo`, `tmin` waits for both `tmax` and `trange`

#### CPU configuration

| Variable | CPUs |
|----------|------|
| `tmax` | 27 |
| `tmin` | 1 |
| `trange` | 27 |
| `pr` | 40 |
| `hr` | 20 |
| `ws` | 1 |
| `ws_cide` | 1 |
| `ssrd` | 6 |

#### Status file schema

Written to `/media/data/indices/data_raw/status.yaml`:

```yaml
timestamp: 2025-05-15T15:42:00.000
run_id: scheduled__2025-05-15T15:00:00+00:00
variables:
  termo_tmax: ok
  termo_tmin: not
  pluvio_pr: ok
  ...
```

Key names follow the pattern `<group>_<var>`. `AutomationIndices` polls this file to know when to start each viewer.

---

### 3.2 `data_flow` — interactive single-variable run

**Schedule**: manual  
**File**: `dags/DataFlow.py`

Runs the complete data_flow pipeline for one variable and step configuration. Intended for re-processing, backfills, or debugging.

#### Task graph

```
fetch_data_task → pp → gf → hg → gr → version_task
                   ↓              ↑
                gf_valid ─────────┤
                                  │
                gr_valid ─────────┘
                (gf_valid parent: pp; gr_valid parent: hg)
```

#### Steps

| Step | Display name | CPUs | Memory | Condition |
|------|-------------|------|--------|-----------|
| `pp` | Pre-Processing | 16 | 64 GB | `params.main_process` |
| `gf` | Gap Filling | 1 | 32 GB | `params.main_process` |
| `hg` | Homogenisation | 1 | 32 GB | `params.main_process` |
| `gr` | Gridding | 16 | 64 GB | `params.gridding` |
| `gf_valid` | Gap Filling Validation | 1 | 32 GB | `params.main_process and params.validation` |
| `gr_valid` | Gridding Validation | 1 | 32 GB | `params.gridding and params.validation` |

Steps that do not satisfy their condition are skipped via exit code 99 (handled by `Rscript_cond.sh`).

#### Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `src` | `NO` | Data source: `NO` (use existing), `QC` (copy from QC), or a versioned backup path |
| `var` | `tmax` | Variable to process |
| `trial` | `false` | Trial mode |
| `main_process` | `true` | Run pp/gf/hg |
| `gridding` | `true` | Run gridding |
| `validation` | `true` | Run validation steps |
| `version` | `true` | Create backup version |
| `version_tag` | ` ` | Tag for the backup |

---

### 3.3 `data_flow_all` — parallel trigger

**Schedule**: manual  
**File**: `dags/DataFlowAll.py`

Triggers `data_flow` for all configured variables in parallel using `TriggerDagRunOperator`. `max_active_tasks=3` limits simultaneous pipeline runs to avoid resource exhaustion.

---

### 3.4 `quality_control` — interactive QC

**Schedule**: manual  
**File**: `dags/QualityControl.py`

Runs quality control for one variable group. Single DockerOperator on `lcsc-r-dataflow:latest`:

```
Command: Rscript --vanilla ./R/main.R [--trial] <var>
Working dir: /media/data/qualitycontrol/
```

Email notifications are sent on both success and failure (`on_success_callback` / `on_failure_callback`).

Parameters: `var` (variable group), `trial`, `version`, `version_tag`.

---

## 4. Shared helpers (`dags/lcsc_common/`)

### `df_helper.py`

- `buildDfTrtask(dag, task_id, conn, conn_s3, cpus, var)`: constructs a `DockerOperator` for the real-time data_flow task; handles all mount and environment variable configuration
- `getDfVars()`: reads the list of variables from `data_flow/R/config.yml` (falls back to hardcoded list)
- `getDfSrc()`: enumerates available backup versions from `/media/data/geogrid/data-old/`
- `tr_mounts`: the bind-mount list passed to every DockerOperator

### `qc_helper.py`

Equivalent helper for the quality control pipeline.

### `yaml.py`

`readYaml(file, path)`: thin wrapper around `yaml.safe_load` for reading pipeline configuration files.

---

## 5. Data directory layout

Created by `scripts/create_dirs.sh` from `data-skel/`:

```
/media/data/
├── geogrid/
│   ├── data_raw/       # Raw AEMET station data
│   ├── data/           # Processed intermediate files
│   │   └── rt/gr/      # Real-time gridded NetCDF output
│   ├── out/            # Validation/diagnostics output
│   └── data-old/       # Versioned backups
├── qualitycontrol/
│   ├── data_raw/
│   ├── data/
│   ├── out/
│   └── data-old/
├── indices/            # Consumed by AutomationIndices
│   └── data_raw/
│       └── status.yaml # Written by tr_full_dag
└── webartifacts/       # Consumed by AutomationWebArtifacts
```

---

## 6. Operations

### Checking pipeline status

The Airflow UI at `http://localhost:8080` shows DAG run status, individual task states, and logs. The nginx file browser at `http://localhost:8081` provides direct access to the output directories.

### Re-running a variable

Trigger `data_flow` manually from the Airflow UI, selecting the variable and desired steps. Use `src=QC` to re-copy quality-controlled data before processing.

### Adding a new variable

1. Add the variable to `data_flow/R/config.yml` (in the `libs/` checkout)
2. Add it to the appropriate group in `flows` in `DailyDag.py`
3. Add a `CPU_CONFIG` entry

### Stopping the stack

```bash
sh scripts/af_compose.sh down
```

To remove all data (including the Airflow metadata database):

```bash
sh scripts/mrproper.sh
```
