import pathlib



def obtener_extension(file_name):
    archivo = pathlib.Path(file_name)

    extension = archivo.suffix
    nueva_extension = extension.lower().lstrip('.')



    return nueva_extension

