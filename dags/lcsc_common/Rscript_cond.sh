#!/bin/bash

if [ -z $DF_EXECUTE ];
then
    echo "Asuming DF_EXECUTE=TRUE"
    DF_EXECUTE="true"
fi

if [ ! ${DF_EXECUTE^^} == "TRUE" ];
then
    echo "Ommiting..."
    # mark as skiped
    exit 99 
fi

echo RScript $@
Rscript $@