# Diseño
Para la entrega se ha decido crear una VM que contenga un Airflow con el DAG que realize todo el proceso de rejillas

Este repo contiene los ficheros necesarios para levantar el servicio en cualquier maquina (mediante docker)

## Decisiones de diseño

* Dos Dags
  * Descarga del codigo de data flow https://github.com/lcsc/data_flow.git
  * Dag del proceso propiamente dicho.
* Dag debe notificar estado por email
  * Usando credenciales guardadas.
* Carpeta de entrada y de salida
  * El usuario debe poner "manualmente" los ficheros ahi
  * Al importar la VM, podra montar o exportar las carpetas por NFS (o por cualquier otro protocolo)
* En la carpeta de entrada habra un `config.yaml`
  * El dag sera parametrizable para usar otro `yaml`
* Durante la instalacion del servicio habra que configurar las credenciales en el AirFlow
  * Email (notifiaciones) y Git (update del codigo)
  * Añadir scripts para facilitar
* Dejaremos en Genoma un DataSet basico de pruebas
* Añadir scripts para:
  * Descargar el codido de git (sin tener que lanzar el dag)
  * Realizar el proceso sin dag (para facilitar la migracion a Drago/Trueno si fuera necesario)

## Estrucutra de ficheros esperada
```
/
├─ /home/user/
│  ├─ AutomationGeoGrid/ <-- Este git
│  │  ├─ compose/
│  │  ├─ docker/
│  │  ├─ dags/
│  │  │  ├─ DataFlow.py
│  │  │  ├─ GitDownload.py
│  │  │  ├─ LogRotate.py
│  │  ├─ scripts/
│  │  ├─ README.md
│  ├─ GeoGridAirflow
│  │  ├─ logs/
│  │  ├─ config/
│  │  ├─ plugins/
│  │  ├─ libs/
│  │  │  ├─ data_flow/  <-- Git https://github.com/lcsc/data_flow.git
│  ├─ ...
├─ /media/data/geogrid/  
│  ├─ config.yaml
│  ├─ in/               <-- Ficheros entrada
│  ├─ steps/
│  │  ├─ qc/
│  ├─ out/              <-- Ficheros de salida

```
