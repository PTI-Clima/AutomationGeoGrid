# Repositorio de Datos Quality Control - Versiones anteriores
Directorio con las versiones guardadas como histórico. Como parámetro del
proceso, o DAG, se puede indicar que se guarde una versión al final del mismo.
En este caso se creará una copia tal cual del directorio `../data` en esta 
carpeta de versiones. La nueva carpeta será renombrada para tener un código de
fecha en su nombre.

Opcionalmente, se puede incluir una etiqueta o TAG para poder identificar estas
versiones más fácilmente.

Ejemplo de estructura de carpetas:
```
/.../qualitycontrol   <-- Raíz
|  ├─ data-old/     <-- Versiones anteriores
│  │  ├─ data-YYYYMMDD-HHMMSS     <-- Versión sin tag
│  │  ├─ data-YYYYMMDD-HHMMSS-TAG <-- Versión con tag
```