# Proceso de instalacion
Una vez que tengamos la maquina creada hay que seguir estos pasos

```bash
su - dataflow
cd
git clone https://github.com/lcsc/AutomationGeoGrid
cd AutomationGeoGrid
./scripts/create_env.sh 
# Modificamos el fichero .env
# Depende de cada instalacion
nano compose/.env
# Creamos los directorios
./scripts/create_dirs.sh 
./scripts/docker_build.sh
./scripts/af_compose.sh up -d
```
