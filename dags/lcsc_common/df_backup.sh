#!/bin/bash

if [ -z $DF_VERSION_EXECUTE ];
then
    echo "Asuming DF_VERSION_EXECUTE=TRUE"
    DF_VERSION_EXECUTE="true"
fi

if [ ! ${DF_VERSION_EXECUTE^^} == "TRUE" ];
then
    echo "Ommiting..."
    # mark as skiped
    exit 99 
fi


DF_DATA_RAW_DIR=/media/data/geogrid/data_raw
DF_DATA_DIR=/media/data/geogrid/data
DF_OUT_DIR=/media/data/geogrid/out
DF_VERSIONS_DIR=/media/data/geogrid/data-old

#GRD_SELECTOR=${QC_DATA_RAW_DIR}/grd*.rda


CODE=$(date +"%Y%m%d-%H%M%S")
if [ $# -eq 1 ]; then
    CODE=${CODE}-$1
fi

DF_VER_DIR=${DF_VERSIONS_DIR}/data-${CODE}




echo "Saving Version: $CODE"
mkdir -p ${DF_VER_DIR}
cp -av ${DF_DATA_DIR}/* ${DF_VER_DIR}/.
#cp -av ${GRD_SELECTOR} ${DF_VER_DIR}/.

#echo 
#echo "Cleaning out_dir "
#rm -r ${DF_OUT_DIR}/*

#echo "Copying out data"
#cp -av ${DF_DATA_DIR}/qc/*.RData ${QC_OUT_DIR}/.
#cp -av ${GRD_SELECTOR} ${QC_OUT_DIR}/.