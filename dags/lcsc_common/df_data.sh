#!/bin/bash

QC_SRC_DIR="/media/data/qualitycontrol/out/*.RData"
DF_OUT_DIR="/media/data/geogrid/data"


if [ -z $DF_SOURCE ];
then
    echo "Asuming DF_SOURCE=NO"
    DF_SOURCE="NO"
fi

CP_SRC_DIR=""
CP_OUT_DIR=""

case ${DF_SOURCE^^} in

    NO)
    echo "Ommiting..."
    # mark as skiped
    exit 99 
    ;;

    QC)
    CP_SRC_DIR=${QC_SRC_DIR}
    CP_OUT_DIR="${DF_OUT_DIR}/qc/"
    ;;

    *)
    if [ -d $DF_SOURCE ];
    then
        CP_SRC_DIR="${DF_SOURCE}"/*
        CP_OUT_DIR="${DF_OUT_DIR}"
    else
        echo "$DF_SOURCE" is not a valid directory
        exit 1
    fi
    ;;
esac

echo "Deleting ${DF_OUT_DIR}"
rm -r ${DF_OUT_DIR}/*
mkdir -p ${CP_OUT_DIR}

echo "Coping data to ${CP_OUT_DIR}"
cp -av ${CP_SRC_DIR} ${CP_OUT_DIR}
