from pathlib import Path
import shutil
#descarta todos os itens dentro da pasta artefatos_baixados
def descarte_artefatos():
    pasta = Path('artefatos_baixados')
    for item in pasta.iterdir():
        if item.is_file():
            item.unlink()
        elif item.is_dir():
            shutil.rmtree(item)
            
def descarte_planilhas():
    pasta = Path('Planilhas')
    for item in pasta.iterdir():
        shutil.rmtree(item)
def descarte_residuo_tecnologico():
    descarte_artefatos()
    descarte_planilhas()