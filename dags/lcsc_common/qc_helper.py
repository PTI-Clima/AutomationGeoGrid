from docker.types import Mount
import os
from lcsc_common.yaml import readYaml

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