#!/bin/sh
# add a credential to AirFlow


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


if [ $# -gt 0 ]; then
    exec $REPO_DIR/scripts/af_compose.sh run --rm airflow-cli "${@}"
else
    exec $REPO_DIR/scripts/af_compose.sh run --rm airflow-cli
fi
#airflow connections -a --conn_id hive_cli_test --conn_type hive_cli --conn_host something/something