#!/bin/sh
case "$1" in
    Username*) exec echo "$user" ;;
    Password*) exec echo "$password" ;;
esac

