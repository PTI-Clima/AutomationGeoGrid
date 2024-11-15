#!/bin/sh
# start a bash like qc


REPO_DIR=$(git rev-parse --show-toplevel)
RES=$?
if [ $RES -ne 0 ]  
then
    echo "git rev-parse failed"
    REPO_DIR=/home/$USER/AutomationGeoGrid
fi  

. ${REPO_DIR}/scripts/env.sh

if [ ! -f $REPO_DIR/compose/.env ]
then
    echo "compose/.env does not exist, exiting"
    exit 1
fi
. $REPO_DIR/compose/.env


docker run -it --rm \
    -v ${REPO_FILES}/dags:/opt/airflow/dags \
    -v ${AIRFLOW_PROJ_DIR}/logs:/opt/airflow/logs \
    -v ${AIRFLOW_PROJ_DIR}/config:/opt/airflow/config \
    -v ${AIRFLOW_PROJ_DIR}/plugins:/opt/airflow/plugins \
    -v ${AIRFLOW_PROJ_DIR}/libs:/opt/airflow/libs \
    -v ${MEDIA_FILES}/qualitycontrol/data_raw:/media/data/qualitycontrol/data_raw \
    -v ${MEDIA_FILES}/qualitycontrol/data:/media/data/qualitycontrol/data \
    -v ${MEDIA_FILES}/qualitycontrol/out:/media/data/qualitycontrol/out \
    -v ${AIRFLOW_PROJ_DIR}/libs/quality_control:/media/data/qualitycontrol/quality_control \
    -v ${AIRFLOW_PROJ_DIR}/libs/quality_control/R:/media/data/qualitycontrol/R \
    -v /tmp:/tmp \
    -e DAG_ROOT_PATH=${REPO_FILES}/dags \
    -w /media/data/qualitycontrol/ \
    -u ${AIRFLOW_UID} \
    --env-file ${REPO_FILES}/dags/docker_operator.env \
    lcsc-r-dataflow:latest bash