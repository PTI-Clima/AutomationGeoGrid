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
│  │  │  ├─ DataFlow.py    <-- dag con el proceso
│  │  │  ├─ GitDownload.py <-- dag para descargar las librerias
│  │  │  ├─ LogRotate.py   <-- dag para limpiar los logs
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
De una forma un poco mas grafica:

![Componentes](./images/Architecture-objs.svg)

## Procesos
El objetivo de diseño es que el usuario deje los ficheros en la carpeta de entrada, se conecte a la pagina del airflow y desde ahi lance el proceso para una variable. Al cabo de un tiempo el dag haya terminado y deje en la carpeta out los grids generados.

![Proceso](./images/Architecture-process.svg)

Un poco más en detalle el dag `data_flow` utiliza la libreria descargada de (https://github.com/lcsc/data_flow.git) para ir leyendo los ficheros de entrada, guardar cada paso intermedio (`rds`, reportes, ...) en la carpeta steps y finalmente dejar los grids terminados en la carpeta out.

Para poder actualizar el codigo del flujo se incluira tambien un dag `GitUpdate` para que el usuario pueda actualizarse la libreria. Aunque por defecto la VM se dejara con la version correcta.

### Dudas
Son dudas más referidas al dag
* El Dag se ejecuta por variable ¿Convendria tener otro, que lance el dag con las diferentes variables?
* Configurar el YAML
* Configurar los pasos
* Ubicacion de los reportes
* Correos a enviar ¿?

## Interaccion con otros procesos
Este es el primer paso de otros procesos (Generacion de indices y de artefactos). Hemos decidido tener una VM para cada uno de estos pasos y la idea es replicar esta "arquitectura" en los tres y luego enlazarlos para hacer el flujo completo.

![Tres sistemas](./images/Architecture-3sys.svg)

En resumen es que la carpeta `out` de un paso, se enlace de alguna forma con la carpeta `in` del paso siguiente.