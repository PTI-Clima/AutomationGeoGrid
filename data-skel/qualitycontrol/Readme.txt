# Repositorio de Datos Quality Control

Esta es la carpeta repositorio del proceso del control de calidad de los datos
crudos recibidos para construir los diferentes servicios climaticos.

Se parte de los datos en CSV y se procesan segun su tipo, Termicos, 
Pluviometricos, ... Generando ficheros RData e informes para cada variable
procesada.

La estructura de ficheros es la siguiente:

```
/.../qualitycontrol   <-- Raíz
│  ├─ data_raw        <-- Ficheros de entrada (CSV)
│  ├─ data/           <-- Directorio de Trabajo
│  │  ├─ qc/           <-- Resultado del control de calidad
│  │  │  ├─TMAX.RData    <-- Fichero RData con la variable TMAX
│  │  │  ├─TMAX.html     <-- Reporte de la variable TMAX
│  │  │  ├─..._reports/  <-- Carpeta con ficheros del reporte
│  │  │  ├─ ...           <-- Resto de Variables
|  ├─ data-old/       <-- Versiones anteriores
│  │  ├─ data-YYYYMMDD-HHMMSS     <-- Versión sin tag
│  │  ├─ data-YYYYMMDD-HHMMSS-TAG <-- Versión con tag
│  ├─ out/              <-- Ficheros de salida de la última generación. 
```

El repositorio consta de 4 partes, "Datos de entrada", "Directorio de trabajo",
"Copias versionadas" y "Datos de salida".

## Datos de Entrada
En "Datos de entrada" o ".../qualitycontrol/data_raw/" deben estar los 
ficheros CVS. Deben copiarse a mano. Se recomienda usar una carpeta compartida
por NFS o similar.

## Directorio de Trabajo
La carpeta ".../qualitycontrol/data_raw/" es la carpeta que va a ir siendo
modificada por el proceso, por lo que se puede considerar viva. Una vez
finalizado el proceso contendra toda la información generada por el proceso.

Para cada variable se creara un fichero RData con la informacion procesable en 
R y un reporte HTML con el resumen de dicha variable. Si es necesario se creara
tambien una carpeta con todos los ficheros que el reporte necesite.

## Copias Versionadas
Dentro de los parámetros del dag se permite crear versiones tras una ejeccucion
exitosa. Y opcionalmente añadirle una etiqueta o TAG. Cada versión será una
copia exacta (`cp -a ...`) de la carpeta data en el momento de la ejecución.
Al nombre de esta nueva carpeta copiada se añadirá la fecha, hora y, si se ha 
parametrizado así, un TAG. Se guardarán en la carpeta ".../qualitycontrol/data-old/"

## Carpeta de salida.
Un parte del paso de versionado es crear la carpeta ".../qualitycontrol/out". 
En ella se guardarán los ficheros que necesitan pasos posteriores. Solo se
copiaran los ficheros .RData, uno por cada tipo de dato.