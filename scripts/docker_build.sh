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

docker rmi lcsc-r-dataflow:latest

docker build ${REPO_DIR}/docker/R_DevContainer -t lcsc-r-dataflow:latest \
 --build-arg VARIANT=4.3 \
 --build-arg BASE_IMAGE=tidyverse \
 --build-arg HDF5_BRANCH=chunk_functions \
 --build-arg NCARTIFACTGENERATOR_BRANCH=master

exit 0
docker rmi apache/airflow-git:2.10.2-python3.9

docker build ${REPO_FILES}/docker/airflow-git -t apache/airflow-git:2.10.2-python3.9