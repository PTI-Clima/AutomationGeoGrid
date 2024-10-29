from docker.types import Mount
import os
from lcsc_common.yaml import readYaml

REPO_FILES = os.environ.get('DOCKER_VOLUME_REPO_DIR')
AIRFLOW_PROJ_DIR = os.environ.get('DOCKER_VOLUME_PROJ_DIR')
MEDIA_FILES = os.environ.get('DOCKER_VOLUME_MEDIA_DIR')
YAML_PATH="/opt/airflow/libs/data_flow/R"
YAML_FILE="config.yml"


def getDfVars():
    ret= ['tmax', 'tmin', 'pr', 'hr', 'hr2', 'inso', 'p', 'p2', 'ssrd', 'ws', 'ws2', 'wmax', 'wd', 'wmaxd']
    if os.path.exists(YAML_PATH+"/"+YAML_FILE):
        data = readYaml(YAML_FILE,YAML_PATH)
        ret =[]
        for var in data:
            if(var == 'default'): continue
            ret.append(var)

    return ret