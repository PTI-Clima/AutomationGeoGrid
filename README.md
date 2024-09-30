# AutomationGeoGrid
Geographic Grid Automation Files


## Steps

> NOTE: Hasta que no este el manual de creador VMs


```bash
sh scripts/create_env.sh
#modificar compose/.env
sh scripts/create_dirs.sh

sh scripts/af_compose.sh up -d
#Esperar hasta healthy (http://localhost:8080)
sh scripts/af_add_cred.sh email email_cfg smtpin.csic.es csic_lcsc [paswd]
sh scripts/af_add_cred.sh generic git_auth github.com [user] [token]

```