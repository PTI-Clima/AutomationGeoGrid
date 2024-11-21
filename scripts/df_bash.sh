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
    -v ${MEDIA_FILES}/geogrid/data_raw:/media/data/geogrid/data_raw \
    -v ${MEDIA_FILES}/geogrid/data:/media/data/geogrid/data \
    -v ${MEDIA_FILES}/geogrid/out:/media/data/geogrid/out \
    -v ${AIRFLOW_PROJ_DIR}/libs/data_flow:/media/data/geogrid/data_flow \
    -v ${AIRFLOW_PROJ_DIR}/libs/data_flow/R:/media/data/geogrid/R \
    -v /tmp:/tmp \
    -e DAG_ROOT_PATH=${REPO_FILES}/dags \
    -w /media/data/geogrid/ \
    -u ${AIRFLOW_UID} \
    --env-file ${REPO_FILES}/dags/docker_operator.env \
    -m 64g \
    -c 16 \
    lcsc-r-dataflow:latest bash


# docker run -it --rm -m 64gb -c 16 lcsc-r-dataflow:latest bash
# apt install pv
# head -c 100G /dev/zero | pv -L 1000m | tail > /dev/null