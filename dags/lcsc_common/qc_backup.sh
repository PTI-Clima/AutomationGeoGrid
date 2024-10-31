#!/bin/bash

if [ -z $QC_VERSION_EXECUTE ];
then
    echo "Asuming QC_VERSION_EXECUTE=TRUE"
    QC_VERSION_EXECUTE="true"
fi

if [ ! ${QC_VERSION_EXECUTE^^} == "TRUE" ];
then
    echo "Ommiting..."
    # mark as skiped
    exit 99 
fi

QC_DATA_RAW_DIR=/media/data/qualitycontrol/data_raw
QC_DATA_DIR=/media/data/qualitycontrol/data
QC_OUT_DIR=/media/data/qualitycontrol/out
QC_VERSIONS_DIR=/media/data/qualitycontrol/data-old

GRD_SELECTOR=${QC_DATA_RAW_DIR}/grd*.rda


CODE=$(date +"%Y%m%d-%H%M%S")

if [ $# -eq 1 ]; then
    CODE=${CODE}-$1
fi

QC_VER_DIR=${QC_VERSIONS_DIR}/data-${CODE}




echo "Saving Version: $CODE"
mkdir -p ${QC_VER_DIR}
cp -av ${QC_DATA_DIR}/* ${QC_VER_DIR}/.
cp -av ${GRD_SELECTOR} ${QC_VER_DIR}/.

echo 
echo "Cleaning out_dir "
rm -r ${QC_OUT_DIR}/*

echo "Copying out data"
cp -av ${QC_DATA_DIR}/qc/*.RData ${QC_OUT_DIR}/.
cp -av ${GRD_SELECTOR} ${QC_OUT_DIR}/.