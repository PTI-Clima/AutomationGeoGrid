# Repositorio de Datos WebArtifact - Directorio de Trabajo
En esta carpeta es la usada por el proceso de generación de artefactos Web
como directorio de trabajo. Mientras este en activo el proceso irá modificando
esta carpeta y sus ficheros. Una vez terminado será el último resultado del
mismo.

Para cada visor existirá una carpeta con su acrónimo o identificador conteniendo
los artefactos (ficheros) necesarios para su ejeccucion. Existira un fichero
JSON con los metadatos necesarios para usar las diferentes series que contienen
los NC. Y una carpeta con los datasets de dichas series.

La estructura de ficheros esperada es:
```
/.../webartifacts   <-- Raíz
│  ├─ data/           <-- Directorio de Trabajo
│  │  ├─ etm/           <-- Artefactos de Extreme Temperature Monitor
│  │  │  ├─ times.json    <-- Metadatos necesarios por el visor
│  │  │  ├─ ...           <-- Resto de ficheros
│  │  ├─ epm/           <-- Artefactos de Extreme Precipitation Monitor
│  │  │  ├─ ...           <-- Ficheros de epm
│  │  ├─ ../            <-- Resto de visores
```

Los visores con sus acrónimos son:
* "amm"  -> AgroMetereolgy Monitor
   Sistema de información agrometeorológica
* "attm" -> Attribution Montior
   Detección y atribución operativas de extremos meteorológicos y climáticos a cambio Climático
* "ccm"  -> Climatic Change Monitor
   Sistema de monitorización del cambio climático a partir de indicadores
* "epm"  -> Extreme Precipitation Monitor
   Servicio de monitorización y predicción de eventos de precipitación intensa
* "etm"  -> Extreme Temperature Monitor
   Servicio de monitorización y predicción de riesgo de olas de calor o frío
* "fri"  -> Fire Risk Index
   Servicio de índices y riesgo meteorológico de incendios forestales
* "sri"  -> Solar Radiation Index
   Servicio de monitorización y predicción de radiación para energía solar
* "wind" -> Wind Monitor
   Servicio de monitorización y predicción de viento para energía eólica

