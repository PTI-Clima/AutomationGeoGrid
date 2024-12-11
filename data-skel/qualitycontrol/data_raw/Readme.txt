# Repositorio de Datos Quality Control - Datos de entrada
Esta carpeta contiene los ficheros necesarios para generar los artefactos que
necesitan los visores. 

Se deben de inculir de forma manual los ficheros CVS que se corresponden con 
los datos a tratar y ademas los grids maestros.

```
/.../qualitycontrol <-- Raíz
│  ├─ data_raw        <-- Ficheros de entrada (CSV)
│  │  ├─ grd_can.rda    <-- Grid maestro de Canarias
│  │  ├─ grd_pen.rda    <-- Grid maestro de Peninsula y baleares
│  │  ├─ Maestro_[tipo]_[parte].tar.gz    <-- Fichero con los datos de un tipo..
│  │  ├─ ...            <-- Resto de ficheros
```

Los datos se encuentran repartidos en varios CVS, agrupados por tipo de variable
y en varias partes. Por lo tanto deben exitir multipes ficheros `tar.gz`