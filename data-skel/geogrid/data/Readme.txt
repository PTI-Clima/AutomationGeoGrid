# Repositorio de Datos Geo Grid - Directorio de Trabajo

La carpeta ".../geogrid/data/" es la carpeta que va a ir siendo
modificada por el proceso, por lo que se puede considerar viva. va ir siendo
modificada por las diferentes partes del mismo. Una vezfinalizado el proceso
contendra toda la información generada por el mismo.

Para cada parte del proceso se creara una carpeta con su acrónimo, donde cada
uno generara sus propios ficheros RDS con los datos calculados y los ficheros
HTML de los informes generados. Los procesos son los siguientes:

* pp -> Pre-Procesing
* gf -> Gap Filling
* hg -> Homogenization
* gr -> Gridding
* gf_valid -> Gap Filling Validation
* gr_valid -> Gridding Validation

Adicionalmente existira la carpeta de `qc` con los ficheros `.RData` de salida
del proceso Quality Contron. El dag, tiene una opción para copiarlos
automáticamente si está laa carpeta disponible en la máquina (ya sea
físicamente o montada por NFS)



