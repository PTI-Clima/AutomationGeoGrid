#!/bin/sh

#echo "Calculating Envs"
USER_HOME=/home/$USER
USER_ID=$(id -u)
DOCKER_GID=$(getent group docker | cut -d: -f3)