"""Common Code

Metodos para leer y grabar YAML.

"""

import os
import yaml

def dumpYaml(obj,file,out_path):
    """ Graba un YAML dentro del ${out_path}.

    Args:
        obj (any): Objeto a Grabar, deberia ser un mapa.
        file (str): Nombre del fichero a crear.
    """
    if not os.path.exists(out_path):
        os.makedirs(out_path)
    with open(out_path+'/'+file, 'w') as outfile:
        yaml.dump(obj, outfile, default_flow_style=False)
        outfile.flush()
        os.fsync(outfile)

def omitExpr(Loader, node):
    return "Expr ommited"


def readYaml(file,out_path):
    """ Leee un YAML dentro del ${out_path}.

    Si falla, se lanzara una excepcion y el proceso fallara.
    
    Args:
        file (str): Nombre del fichero a leer.

    Returns:
        (map): Mapa leido del yaml
    """
    ret = None

    with open(out_path+'/'+file, 'r') as infile:
        yaml.add_constructor(u'!expr', omitExpr)
        ret = yaml.load(infile, Loader=yaml.Loader)
        #try:
        #    ret = yaml.safe_load(infile)
        #except yaml.YAMLError as exc: #si falla que falle el proceso...
        #    print(exc)
        
    return ret