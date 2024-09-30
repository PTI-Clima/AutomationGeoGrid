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




if [ $# -eq 5 ]; then
    exec $REPO_DIR/scripts/airflow.sh connections add --conn-type $1 --conn-host $3 --conn-login $4 --conn-password $5 $2
else
    echo "usage :"
    echo "$0 <email|generic> <email_cfg|git_auth> <host> <user> <password>"
fi
# Usage: airflow connections add [-h] [--conn-description CONN_DESCRIPTION] [--conn-extra CONN_EXTRA] [--conn-host CONN_HOST] [--conn-json CONN_JSON]
#                                [--conn-login CONN_LOGIN] [--conn-password CONN_PASSWORD] [--conn-port CONN_PORT] [--conn-schema CONN_SCHEMA] [--conn-type CONN_TYPE]
#                                [--conn-uri CONN_URI]
