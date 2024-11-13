# Proceso de instalacion
Una vez que tengamos la maquina creada hay que seguir estos pasos

```bash
su - dataflow
cd
git clone https://github.com/lcsc/AutomationGeoGrid
cd AutomationGeoGrid
./scripts/create_env.sh 
# Modificamos el fichero .env
# Para el NFS necesitamos UID 1006
nano compose/.env
# Creamos los directorios
./scripts/create_dirs.sh 
./scripts/docker_build.sh
./scripts/af_compose.sh up -d
```


# Configuracion Personalizada para el LCSC
## Datos de la Maquina

|||
|-|-|
|**CPU**| 8 cores x 2 socket = 16 cores|
|**Tipo CPU**| x86-64-v2-AES|
|**RAM**| 64GB|
|**IP**|10.58.0.53|
|**HD**|64GB|
|**User**|dataflow/[Pedir]|
|**Root**|root/[Pedir]|
|**Sofware Extra**| Sophos<br/> Prometheus|
|**Usuarios**| dvilas<br/> edumoreno<br/> fergus<br/> mgil<br/> aroyo<br/> blatorre<br/> marretxea<br/> mrondon<br/> atorralba<br/> amar<br/> jvela|

## Configuracion NFS
Vamos usar un servidor NFS como ruta a `/media/data/qualitycontrol/` y `/media/data/geogrid/`

```bash
ssh genoma
cd /data.lcsc/nfs
mkdir -p dag.flows/qualitycontrol
mkdir -p dag.flows/geogrid
exit

ssh dag-data-flow
cd /media
sudo mkdir -p /media/data/qualitycontrol
sudo mkdir -p /media/data/geogrid

sudo apt install nfs-common

sudo sh -c "echo 192.168.2.2:/data.lcsc/nfs/dag.flows/qualitycontrol /media/data/qualitycontrol nfs rw,hard,intr 0 0 >> /etc/fstab"
sudo sh -c "echo 192.168.2.2:/data.lcsc/nfs/dag.flows/geogrid /media/data/geogrid nfs rw,hard,intr 0 0 >> /etc/fstab"

sudo systemctl daemon-reload
sudo mount -a
```
