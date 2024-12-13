# <img src="man/figures/badge.png" alt="image" width="100"/> AutomationGeoGrid

## Summary

AirFlow Directed Acyclic Graphs (DAGs) that launch and control quality control, data flow and indices processes on historical meteorological data.

## Details

DAGs collect tasks together, organized with dependencies and relationships to say how they should run.

## Instructions

> NOTE: Hasta que no este el manual de creador VMs

```bash
sh scripts/create_env.sh
#modificar compose/.env
sh scripts/create_dirs.sh

sh scripts/af_compose.sh up -d
#Esperar hasta healthy (http://localhost:8080)
sh scripts/af_add_cred.sh email email_cfg smtpin.csic.es csic_lcsc [paswd]
sh scripts/af_add_cred.sh generic git_auth github.com [user] [token]
sh scripts/af_add_user.sh aemet [password] aemet@aemet.es Aemet "User" Viewer


```
