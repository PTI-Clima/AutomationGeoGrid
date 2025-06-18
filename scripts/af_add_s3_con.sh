#!/bin/sh
# add a credential to AirFlow


REPO_DIR=$(git rev-parse --show-toplevel)
RES=$?
if [ $RES -ne 0 ]  
then
    echo "git rev-parse failed"
    REPO_DIR=/home/$USER/AutomationIndices
fi  

. ${REPO_DIR}/scripts/env.sh

if [ ! -f $REPO_DIR/compose/.env ]
then
    echo "compose/.env does not exist, exiting"
    exit 1
fi




if [ $# -eq 6 ]; then
    exec $REPO_DIR/scripts/airflow.sh connections add --conn-type generic --conn-host $2 --conn-port $3 --conn-schema $4  --conn-login $5 --conn-password $6 $1
else
    echo "usage :"
    echo "$0 <name> <host> <port> <bucket> <access_key> <secret_key>"
fi
# Usage: airflow connections add [-h] [--conn-description CONN_DESCRIPTION] [--conn-extra CONN_EXTRA] [--conn-host CONN_HOST] [--conn-json CONN_JSON]
#                                [--conn-login CONN_LOGIN] [--conn-password CONN_PASSWORD] [--conn-port CONN_PORT] [--conn-schema CONN_SCHEMA] [--conn-type CONN_TYPE]
#                                [--conn-uri CONN_URI]