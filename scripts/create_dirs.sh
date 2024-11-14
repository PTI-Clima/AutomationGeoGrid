#!/bin/sh

REPO_DIR=$(git rev-parse --show-toplevel)
RES=$?
if [ $RES -ne 0 ]  
then
    echo "git rev-parse failed"
    REPO_DIR=/home/$USER/AutomationGeoGrid
fi  

. $REPO_DIR/scripts/env.sh

if [ ! -f $REPO_DIR/compose/.env ]
then
    echo "compose/.env does not exist, creatring"
    . ${REPO_DIR}/scripts/create_env.sh
    
fi
. $REPO_DIR/compose/.env


mkdir -p ${AIRFLOW_PROJ_DIR}/logs
mkdir -p ${AIRFLOW_PROJ_DIR}/config
mkdir -p ${AIRFLOW_PROJ_DIR}/plugins
mkdir -p ${AIRFLOW_PROJ_DIR}/libs

sudo mkdir -p /media/data/geogrid/
sudo chown $AIRFLOW_UID /media/data/geogrid/
mkdir -p /media/data/geogrid/data_raw
mkdir -p /media/data/geogrid/data
mkdir -p /media/data/geogrid/out
sudo chown $AIRFLOW_UID -R /media/data/geogrid/


sudo mkdir -p /media/data/qualitycontrol/
sudo chown $AIRFLOW_UID /media/data/qualitycontrol/
mkdir -p /media/data/qualitycontrol/data_raw
mkdir -p /media/data/qualitycontrol/data
mkdir -p /media/data/qualitycontrol/out
sudo chown $AIRFLOW_UID -R /media/data/qualitycontrol/