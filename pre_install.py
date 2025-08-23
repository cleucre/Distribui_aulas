#!/usr/bin/env python

"""
Script de pré-instalação para remover completamente o pacote bson antes de instalar o pymongo.
Este script deve ser executado antes da instalação das dependências no Render.
Especialmente importante para Python 3.13 onde há conflitos conhecidos.
"""

import subprocess
import sys
import os
import shutil
import site

def main():
    print("Iniciando script de pré-instalação...")
    print(f"Versão do Python: {sys.version}")
    
    # Tenta desinstalar o pacote bson se estiver instalado
    try:
        print("Tentando remover o pacote bson via pip...")
        subprocess.check_call([sys.executable, "-m", "pip", "uninstall", "-y", "bson"])
        print("Pacote bson removido com sucesso via pip!")
    except subprocess.CalledProcessError:
        print("O pacote bson não estava instalado ou não pôde ser removido via pip.")
    
    # Tenta remover manualmente quaisquer diretórios bson residuais
    site_packages = site.getsitepackages()
    for site_pkg in site_packages:
        bson_path = os.path.join(site_pkg, 'bson')
        if os.path.exists(bson_path) and os.path.isdir(bson_path):
            print(f"Removendo diretório bson residual em: {bson_path}")
            try:
                shutil.rmtree(bson_path)
                print(f"Diretório {bson_path} removido com sucesso!")
            except Exception as e:
                print(f"Erro ao remover diretório {bson_path}: {e}")
    
    # Verifica se o pymongo está instalado e sua versão
    try:
        import pkg_resources
        pymongo_version = pkg_resources.get_distribution("pymongo").version
        print(f"Versão atual do pymongo: {pymongo_version}")
    except (pkg_resources.DistributionNotFound, ImportError):
        print("O pymongo não está instalado.")
    
    # Tenta instalar a versão específica do pymongo compatível com Python 3.13
    try:
        print("Instalando pymongo[srv]==4.6.1...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pymongo[srv]==4.6.1"])
        print("pymongo[srv]==4.6.1 instalado com sucesso!")
    except subprocess.CalledProcessError as e:
        print(f"Erro ao instalar pymongo[srv]==4.6.1: {e}")
    
    print("Script de pré-instalação concluído.")

if __name__ == "__main__":
    main()