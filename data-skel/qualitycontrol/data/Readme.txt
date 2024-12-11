# Repositorio de Datos Quality Control - Directorio de Trabajo
En esta carpeta es la usada por el proceso de control de calidad como directorio
de trabajo. Mientras este en activo el proceso irá modificando esta carpeta y 
sus ficheros. Una vez terminado será el último resultado del mismo.

Para cada variable se creara un fichero RData con la informacion procesable en 
R y un reporte HTML con el resumen de dicha variable. Si es necesario se creara
tambien una carpeta con todos los ficheros que el reporte necesite.

La estructura de ficheros esperada es:
```
/.../webartifacts   <-- Raíz
│  ├─ data/           <-- Directorio de Trabajo
│  │  ├─ qc/           <-- Resultado del control de calidad
│  │  │  ├─TMAX.RData    <-- Fichero RData con la variable TMAX
│  │  │  ├─TMAX.html     <-- Reporte de la variable TMAX
│  │  │  ├─..._reports/  <-- Carpeta con ficheros del reporte
│  │  │  ├─ ...           <-- Resto de Variables
```

El DAG procesa de golpe todas las variables que pertenecen al mismo grupo o
tipo. Los tipos son los siguientes:
* Termo
* pluvio
* canmaxpcp
* humedad
* presion
* viento
* insolacion
* radiacion