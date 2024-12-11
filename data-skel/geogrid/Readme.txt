# Repositorio de Datos Geo Grid

Esta es la carpeta repositorio del proceso de generación de los grids de las
diferentes variables usadas por los servicios climáticos.

EL objetivo de este proceso es leer los datos ya procesados por el control de
calidad y generar mapas o grids para cada variable. Este proceso consta de
varios pasos que deben ser ejecutados secuencialmente para cada una de las
variables.

La estructura de ficheros es la siguiente:

```
/.../geogrid   <-- Raíz
│  ├─ data_raw        <-- Ficheros de entrada (grids de referencia)
│  ├─ data/           <-- Directorio de Trabajo
│  │  ├─ qc/           <-- Ficheros de Salida del proceso QC
│  │  │  ├─ *.RData    <-- Solo son necesarios los RData
│  │  ├─ pp/           <-- Ficheros de salida del proceso Pre-Procesing
│  │  │  ├─ tmax.html    <-- Reporte de TMAX
│  │  │  ├─ tmax.rds     <-- Datos R de TMAX
│  │  │  ├─ tmin.html    <-- Reporte de TMIN
│  │  │  ├─ tmin.rds     <-- Datos R de TMIN
│  │  │  ├─ ...          <-- Ficheros RDS e informes del resto de variables
│  │  ├─ .../            <-- Resto de procesos (Gap filling, Homogenization, ...)
|  ├─ data-old/       <-- Versiones anteriores
│  │  ├─ data-YYYYMMDD-HHMMSS     <-- Versión sin tag
│  │  ├─ data-YYYYMMDD-HHMMSS-TAG <-- Versión con tag
│  ├─ out/              <-- Ficheros de salida de la última generación. 
```

El repositorio consta de 4 partes, "Datos de entrada", "Directorio de trabajo",
"Copias versionadas" y "Datos de salida".

## Datos de Entrada
En "Datos de entrada" o ".../geogrid/data_raw/" deben estar los grids de
referencia necesarios para poder calcular.

Los ficheros de Quality control deben estar en `.../geogrid/data/qc`, El dag,
tiene una opción para copiarlos automáticamente si está laa carpeta disponible
en la máquina (ya sea físicamente o montada por NFS)

## Directorio de Trabajo
La carpeta ".../geogrid/data/" es la carpeta que va a ir siendo
modificada por el proceso, por lo que se puede considerar viva. Una vez
finalizado el proceso contendra toda la información generada por el proceso.

Para cada parte del proceso se creara una carpeta con su acrónimo, donde cada
uno generara sus propios ficheros RDS con los datos calculados y los ficheros
HTML de los informes generados. 

Adicionalmente existira la carpeta de `qc` con los ficheros `.RData` de salida
del proceso Quality Contron. El dag, tiene una opción para copiarlos
automáticamente si está laa carpeta disponible en la máquina (ya sea
físicamente o montada por NFS)

## Copias Versionadas
Dentro de los parámetros del dag se permite crear versiones tras una ejeccucion
exitosa. Y opcionalmente añadirle una etiqueta o TAG. Cada versión será una
copia exacta (`cp -a ...`) de la carpeta data en el momento de la ejecución.
Al nombre de esta nueva carpeta copiada se añadirá la fecha, hora y, si se ha 
parametrizado así, un TAG. Se guardarán en la carpeta ".../geogrid/data-old/"

## Carpeta de salida.
Un parte del paso de versionado es crear la carpeta ".../geogrid/out". 
En ella se guardarán los ficheros que necesitan pasos posteriores, en este caso
el proceso de generacion de indices y el proceso de generacion de Artefactos web