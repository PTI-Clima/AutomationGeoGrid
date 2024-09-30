#!/bin/sh

#Idealmente deberia connectarse al airflow y pillar la credencial
case "$1" in
    Username*) exec echo "$user" ;;
    Password*) exec echo "$password" ;;
esac

