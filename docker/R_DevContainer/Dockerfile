ARG VARIANT=4.3
ARG BASE_IMAGE=tidyverse
# ghcr.io/rocker-org/devcontainer/tidyverse:4.3
FROM ghcr.io/rocker-org/devcontainer/${BASE_IMAGE}:${VARIANT}

ARG HDF5_BRANCH=chunk_functions
ARG NCARTIFACTGENERATOR_BRANCH=master

COPY *.sh /usr/local/bin/Rinstall

RUN apt update && apt install -y patch libhdf5-dev libgsl-dev

RUN pwd && mkdir /tmp/hdf5r && cd /tmp/hdf5r && \
    curl https://github.com/HDFGroup/hdf5/releases/download/hdf5-1_14_1-2/hdf5-1_14_1-2-ubuntu-2204.tar.gz -OL && \
    tar -xvzf hdf5-1_14_1-2-ubuntu-2204.tar.gz && \
    tar -xvzf hdf5/HDF5-1.14.2.1-Linux.tar.gz && \
    cp -av HDF5-1.14.2.1-Linux/HDF_Group/HDF5/1.14.2.1/* /usr/


RUN INSTALL_SYS_REQS="true" PAK_VERSION="auto" \
    PACKAGES="ggimage" \
    Rinstall

RUN INSTALL_SYS_REQS="true" PAK_VERSION="auto" \
    PACKAGES="github::lcsc/hdf5r@${HDF5_BRANCH},sf,rworldmap,chron,bit64,unix" \
    Rinstall

RUN INSTALL_SYS_REQS="true" PAK_VERSION="auto" \
    PACKAGES="github::lcsc/ncartifactgenerator@${NCARTIFACTGENERATOR_BRANCH}" \
    Rinstall
# Quality Control
RUN INSTALL_SYS_REQS="true" PAK_VERSION="auto" \
    PACKAGES="pacman,tidyverse,Hmisc,ggpmisc,patchwork,config,argparser" \
    Rinstall
# Main process
RUN INSTALL_SYS_REQS="true" PAK_VERSION="auto" \
    PACKAGES="RcppZiggurat" \
    Rinstall

RUN INSTALL_SYS_REQS="true" PAK_VERSION="auto" \
    PACKAGES="Rfast,RcppArmadillo,chron,snowfall,rnaturalearth,terra,sf,gstat,ncdf4,rnaturalearthdata,reshape" \
    Rinstall

RUN INSTALL_SYS_REQS="true" PAK_VERSION="auto" \
    PACKAGES="ymlthis,dplyr,tidyr,ggplot2,gridExtra,caret,knitr,hydroGOF,kableExtra" \
    Rinstall
RUN INSTALL_SYS_REQS="true" PAK_VERSION="auto" \
    PACKAGES="RPostgres,future,abind,stringi,DBI,aws.s3" \
    Rinstall
RUN INSTALL_SYS_REQS="true" PAK_VERSION="auto" \
    PACKAGES="automap" \
    Rinstall

ENV CONDA_DIR=/opt/conda
ENV PATH=$CONDA_DIR/bin:$PATH
 
# Install Miniconda (x86_64)
RUN wget --quiet https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -O /tmp/miniconda.sh && \
    bash /tmp/miniconda.sh -b -p $CONDA_DIR && \
    rm /tmp/miniconda.sh && \
    conda clean -afy
 
# Accept Terms of Service for all channels non-interactively
RUN conda config --set channel_priority flexible && \
    conda tos accept --override-channels -c pytorch && \
    conda tos accept --override-channels -c conda-forge && \
    conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/main && \
    conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/r
 
# Create the s2gdi_v2 conda environment
COPY environment.yml .
RUN conda env create -f environment.yml && conda clean -afy
 
# Make the conda env's Python available on PATH as a fallback
ENV PATH=$CONDA_DIR/envs/s2gdi_v2/bin:$PATH
