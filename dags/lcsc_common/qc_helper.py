from docker.types import Mount
import os
from lcsc_common.yaml import readYaml

from airflow.providers.docker.operators.docker import DockerOperator

REPO_FILES = os.environ.get('DOCKER_VOLUME_REPO_DIR')
AIRFLOW_PROJ_DIR = os.environ.get('DOCKER_VOLUME_PROJ_DIR')
MEDIA_FILES = os.environ.get('DOCKER_VOLUME_MEDIA_DIR')
QC_YAML_PATH="/opt/airflow/libs/quality_control/R"
QC_TR_YAML_PATH="/opt/airflow/libs/quality_control/R"
QC_YAML_FILE="config.yml"

qc_mounts_base=[
    Mount(source=REPO_FILES+"/dags",target="/opt/airflow/dags", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/logs",target="/opt/airflow/logs", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/config",target="/opt/airflow/config", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/plugins",target="/opt/airflow/plugins", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/libs",target="/opt/airflow/libs", type="bind"),
    Mount(source=MEDIA_FILES+"/qualitycontrol/data_raw",target="/media/data/qualitycontrol/data_raw", type="bind"),
    Mount(source=MEDIA_FILES+"/qualitycontrol/data",target="/media/data/qualitycontrol/data", type="bind"),
    Mount(source=MEDIA_FILES+"/qualitycontrol/out",target="/media/data/qualitycontrol/out", type="bind"),
    Mount(source="/tmp",target="/tmp", type="bind")
    ]
qc_mounts = qc_mounts_base + [
    Mount(source=AIRFLOW_PROJ_DIR+"/libs/quality_control",target="/media/data/qualitycontrol/quality_control", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/libs/quality_control/R",target="/media/data/qualitycontrol/R", type="bind")
    ]

qc_tr_mounts = qc_mounts_base + [
    Mount(source=AIRFLOW_PROJ_DIR+"/libs/quality_control_rt",target="/media/data/qualitycontrol/quality_control", type="bind"),
    Mount(source=AIRFLOW_PROJ_DIR+"/libs/quality_control_rt/R",target="/media/data/qualitycontrol/R", type="bind")
    ]  

def getQcVars():
    ret= ["termo","pluvio","canmaxpcp","humedad","presion","viento_1","viento_2","viento_3","insolacion","radiacion","ERROR"]
    if os.path.exists(QC_YAML_PATH+"/"+QC_YAML_FILE):
        data = readYaml(QC_YAML_FILE,QC_YAML_PATH)
        ret =[]
        for var in data:
            if(var == 'default'): continue
            ret.append(var)

    return ret

def getQcMounts():
    return qc_mounts


def getQcTrVars():
    ret= ["termo","pluvio","canmaxpcp","humedad","presion","viento_1","viento_2","viento_3","insolacion","radiacion","ERROR"]
    if os.path.exists(QC_TR_YAML_PATH+"/"+QC_YAML_FILE):
        data = readYaml(QC_YAML_FILE,QC_TR_YAML_PATH)
        ret =[]
        for var in data:
            if(var == 'default'): continue
            ret.append(var)

    return ret

def getQcTrMounts():
    return qc_tr_mounts


def buildQcTrTask(dag,id,conn,conn_s3, trial=None, var=None):
    if trial is None:
        trial = "{{ '--trial' if params.trial }}"
    elif trial == False:
        trial = ""

    if var is None:
        var = "{{ params.var }}"
        
    job_qc = DockerOperator(
        dag=dag,
        task_id=id,
        image="lcsc-r-dataflow:latest",
        command=f"Rscript --vanilla ./R/main.R {trial} {var}",
        #command="env",
        mounts=getQcTrMounts(),
        working_dir="/media/data/qualitycontrol/",
        auto_remove="success",
        environment={"DAG_ROOT_PATH":REPO_FILES+"/dags",
                     "BBDD_HOST":conn.host,
                     "BBDD_PORT":conn.port,
                     "BBDD_USER":conn.login,
                     "BBDD_PASSWORD":conn.password,
                     "BBDD_DB_NAME":conn.schema,
                     "S3_BUCKET":conn_s3.schema,
                     "S3_ENDPOINT":f"{conn_s3.host}:{conn_s3.port}",
                     "S3_ACCESS_KEY_ID":conn_s3.login,
                     "S3_SECRET_ACCESS_KEY":conn_s3.password,
                     },
        env_file="docker_operator.env",
        user=os.getuid()
    )
    return job_qc