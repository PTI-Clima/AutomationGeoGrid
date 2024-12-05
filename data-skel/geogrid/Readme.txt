# Repositorio de Datos WebArtifact

Esta es la carpeta repositorio del proceso de generación de los Artefactos Web
de los servicios climáticos.

Este proceso lee los grids generados anteriormente, tanto las variables
observadas como los indicies calculados a partir de dichas variables, para
generar los ficheros que necesita el visor web HTML/JavaScript.

La estructura de ficheros es la siguiente:

```
/.../webartifacts   <-- Raíz
│  ├─ data_raw        <-- Ficheros de entrada 
│  ├─ data/           <-- Directorio de Trabajo
│  │  ├─ etm/           <-- Artefactos de Extreme Temperature Monitor
│  │  │  ├─ times.json    <-- Metadatos necesarios por el visor
│  │  │  ├─ ...           <-- Resto de ficheros
│  │  ├─ epm/           <-- Artefactos de Extreme Precipitation Monitor
│  │  │  ├─ ...           <-- Ficheros de epm
│  │  ├─ ../            <-- Resto de visores
|  ├─ data-old/       <-- Versiones anteriores
│  │  ├─ data-YYYYMMDD-HHMMSS     <-- Versión sin tag
│  │  ├─ data-YYYYMMDD-HHMMSS-TAG <-- Versión con tag
│  ├─ out/              <-- Ficheros de salida de la última generación. 
```

El repositorio consta de 4 partes, "Datos de entrada", "Directorio de trabajo",
"Copias versionadas" y "Datos de salida".

## Datos de Entrada
En "Datos de entrada" o ".../webartifacts/data_raw/" deben estar los 
ficheros de salida tanto del data_flow como de los índices. El dag, tiene una 
opción para copiarlos automáticamente si están las carpetas disponibles en la 
máquina (ya sea físicamente o montada por NFS)

## Directorio de Trabajo
La carpeta ".../webartifacts/data_raw/" es la carpeta que va a ir siendo
modificada por el proceso, por lo que se puede considerar viva. Una vez
finalizado el proceso contendra toda la información generada por el proceso.

Para cada visor se creará una carpeta con su acrónimo/identificador y el dag va
a generar los ficheros que el visor necesario, por defecto será una carpeta nc
y un fichero "JSON". El fichero "JSON" contendra Metadatos de los NC
necesarios para visualizar correctamente los datos. La carpeta nc tendrá los nc
transformados en el formato correcto para que las lecturas espaciales y
temporales sean rápidas.

## Copias Versionadas
Dentro de los parámetros del dag se permite crear versiones tras una ejeccucion
exitosa. Y opcionalmente añadirle una etiqueta o TAG. Cada versión será una
copia exacta (`cp -a ...`) de la carpeta data en el momento de la ejecución.
Al nombre de esta nueva carpeta copiada se añadirá la fecha, hora y, si se ha 
parametrizado así, un TAG. Se guardarán en la carpeta ".../webartifacts/data-old/"

## Carpeta de salida.
Un parte del paso de versionado es crear la carpeta ".../webartifacts/out". 
En ella se guardarán los ficheros que necesitan pasos posteriores, en este caso
los visores. No es una copia directa de la carpeta de trabajo, el proceso puede
generar otros ficheros que el visor no necesite. Estos ficheros no serán 
copiados.