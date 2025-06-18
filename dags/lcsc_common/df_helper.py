from docker.types import Mount
import os
from lcsc_common.yaml import readYaml

REPO_FILES = os.environ.get('DOCKER_VOLUME_REPO_DIR')
AIRFLOW_PROJ_DIR = os.environ.get('DOCKER_VOLUME_PROJ_DIR')
MEDIA_FILES = os.environ.get('DOCKER_VOLUME_MEDIA_DIR')
YAML_PATH="/opt/airflow/libs/data_flow/R"
YAML_TR_PATH="/opt/airflow_rt/libs/data_flow/R"
YAML_FILE="config.yml"

DF_VERSIONS_DIR="/media/data/geogrid/data-old"


def getDfVars():
    ret= ['tmax', 'tmin', 'pr', 'hr', 'hr2', 'inso', 'p', 'p2', 'ssrd', 'ws', 'ws2', 'wmax', 'wd', 'wmaxd']
    if os.path.exists(YAML_PATH+"/"+YAML_FILE):
        data = readYaml(YAML_FILE,YAML_PATH)
        ret =[]
        for var in data:
            if(var == 'default'): continue
            ret.append(var)

    return ret

def getDfTrVars():
    ret= ['tmax', 'tmin', 'pr', 'hr', 'hr2', 'inso', 'p', 'p2', 'ssrd', 'ws', 'ws2', 'wmax', 'wd', 'wmaxd']
    if os.path.exists(YAML_PATH+"/"+YAML_FILE):
        data = readYaml(YAML_FILE,YAML_PATH)
        ret =[]
        for var in data:
            if(var == 'default'): continue
            ret.append(var)

    return ret


def getDfSrc():
    ret=['NO','QC']
    if os.path.exists(DF_VERSIONS_DIR):
        for d in os.listdir(DF_VERSIONS_DIR):
            dd=DF_VERSIONS_DIR+"/"+d
            if os.path.isdir(dd):
                ret.append(dd)
    return ret

def getDfTrSrc():
    ret=['NO','QC']
    if os.path.exists(DF_VERSIONS_DIR):
        for d in os.listdir(DF_VERSIONS_DIR):
            dd=DF_VERSIONS_DIR+"/"+d
            if os.path.isdir(dd):
                ret.append(dd)
    return ret