#!/bin/sh

REPO_DIR=$(git rev-parse --show-toplevel)
RES=$?
if [ $RES -ne 0 ]  
then
    echo "git rev-parse failed"
    REPO_DIR=/home/$USER/AutomationGeoGrid
fi  

. ${REPO_DIR}/scripts/env.sh

echo "Compiling Airflow - Compose Env file"
echo "Repo files = ${REPO_DIR}"
echo "User Home = ${USER_HOME}"
echo "User id = ${USER_ID}"
echo "Docker gid = ${DOCKER_GID}"

# El primer user suele tener 1000 (revisar)
echo AIRFLOW_UID=$USER_ID > ${REPO_DIR}/compose/.env
echo AIRFLOW_PROJ_DIR=${USER_HOME}/GeoGridAirflow >> ${REPO_DIR}/compose/.env
echo DOCKER_GID=$DOCKER_GID >> ${REPO_DIR}/compose/.env
echo _PIP_ADDITIONAL_REQUIREMENTS=minio >> ${REPO_DIR}/compose/.env
echo REPO_FILES=${REPO_DIR} >> ${REPO_DIR}/compose/.env
echo MEDIA_FILES=/media/data/geogrid/ >> ${REPO_DIR}/compose/.env