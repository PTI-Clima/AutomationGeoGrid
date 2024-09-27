#!/bin/sh

REPO_DIR=$(git rev-parse --show-toplevel)
RES=$?
if [ $RES -ne 0 ]  
then
    echo "git rev-parse failed"
    REPO_DIR=/home/$USER/AutomationGeoGrid
fi  

. ${REPO_DIR}/scripts/env.sh
if [ -f $REPO_DIR/compose/.env ]
then
. $REPO_DIR/compose/.env
fi


echo "do you want to clean and delete all files"

read -p "Continue (y/n)?" choice
case "$choice" in 
  y|Y ) echo "As you wish..";;
  n|N ) exit 1;;
  * ) echo "invalid, exiting.."; exit 1 ;;
esac

echo "Deleting compose/.env and files of ${AIRFLOW_PROJ_DIR}"
sh $REPO_DIR/scripts/af_compose.sh down --volumes
rm $REPO_DIR/compose/.env

rm -r ${AIRFLOW_PROJ_DIR}/logs
rm -r ${AIRFLOW_PROJ_DIR}/config
rm -r ${AIRFLOW_PROJ_DIR}/plugins
rm -r ${AIRFLOW_PROJ_DIR}/libs