#!/usr/bin/env python

"""
Script de pré-instalação para remover completamente o pacote bson antes de instalar o pymongo.
Este script deve ser executado antes da instalação das dependências no Render.
Especialmente importante para Python 3.13 onde há conflitos conhecidos.

Este script foi aprimorado para lidar com problemas específicos do Python 3.13 no Render,
onde o erro 'ImportError: cannot import name '_get_object_size' from 'bson'' persiste
mesmo após a desinstalação do pacote bson via pip.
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
    
    # Verificação adicional para Python 3.13 - procura por diretórios bson em outros locais
    print("Verificando diretórios bson em outros locais possíveis...")
    # Verificar no diretório do ambiente virtual
    venv_path = os.environ.get('VIRTUAL_ENV')
    if venv_path:
        lib_paths = [
            os.path.join(venv_path, 'lib', f'python{sys.version_info.major}.{sys.version_info.minor}', 'site-packages', 'bson'),
            os.path.join(venv_path, 'lib', 'python3', 'site-packages', 'bson'),
            os.path.join(venv_path, 'lib', 'site-packages', 'bson')
        ]
        for path in lib_paths:
            if os.path.exists(path) and os.path.isdir(path):
                print(f"Encontrado diretório bson em ambiente virtual: {path}")
                try:
                    shutil.rmtree(path)
                    print(f"Diretório {path} removido com sucesso!")
                except Exception as e:
                    print(f"Erro ao remover diretório {path}: {e}")
    
    # Verificar no diretório do projeto
    project_path = os.environ.get('RENDER_PROJECT_DIR', '/opt/render/project/src')
    if os.path.exists(project_path):
        for root, dirs, files in os.walk(project_path):
            if os.path.basename(root) == 'bson' and os.path.exists(os.path.join(root, '__init__.py')):
                print(f"Encontrado diretório bson no projeto: {root}")
                try:
                    shutil.rmtree(root)
                    print(f"Diretório {root} removido com sucesso!")
                except Exception as e:
                    print(f"Erro ao remover diretório {root}: {e}")
    
    # Verifica se o pymongo está instalado e sua versão
    try:
        import pkg_resources
        pymongo_version = pkg_resources.get_distribution("pymongo").version
        print(f"Versão atual do pymongo: {pymongo_version}")
    except (pkg_resources.DistributionNotFound, ImportError):
        print("O pymongo não está instalado.")
    
    # Desinstalar completamente o pymongo antes de reinstalá-lo
    try:
        print("Desinstalando pymongo completamente...")
        subprocess.check_call([sys.executable, "-m", "pip", "uninstall", "-y", "pymongo"])
        print("pymongo desinstalado com sucesso!")
    except subprocess.CalledProcessError:
        print("Erro ao desinstalar pymongo ou pymongo não estava instalado.")
    
    # Verificar e remover quaisquer resíduos do pymongo e bson
    for site_pkg in site_packages:
        pymongo_path = os.path.join(site_pkg, 'pymongo')
        if os.path.exists(pymongo_path) and os.path.isdir(pymongo_path):
            print(f"Removendo diretório pymongo residual em: {pymongo_path}")
            try:
                shutil.rmtree(pymongo_path)
                print(f"Diretório {pymongo_path} removido com sucesso!")
            except Exception as e:
                print(f"Erro ao remover diretório {pymongo_path}: {e}")
    
    # Tenta instalar a versão específica do pymongo compatível com Python 3.13
    try:
        print("Instalando pymongo[srv]==4.6.1...")
        # Forçar reinstalação para garantir que todos os componentes sejam atualizados
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "--force-reinstall", "pymongo[srv]==4.6.1"])
        print("pymongo[srv]==4.6.1 instalado com sucesso!")
        
        # Garantir que a versão correta do dnspython seja instalada (>=2.0.0 para compatibilidade com email-validator)
        print("Instalando dnspython>=2.0.0...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "dnspython>=2.0.0"])
        print("dnspython>=2.0.0 instalado com sucesso!")
        
        # Verificar se a instalação foi bem-sucedida
        try:
            import pymongo
            print(f"Versão do pymongo instalada e importada: {pymongo.__version__}")
            
            # Verificar se o módulo bson do pymongo está funcionando corretamente
            try:
                from pymongo import MongoClient
                print("MongoClient importado com sucesso!")
                
                # Verificar se o módulo bson está funcionando corretamente
                try:
                    from bson import ObjectId
                    print("ObjectId importado com sucesso!")
                    # Testar a criação de um ObjectId
                    obj_id = ObjectId()
                    print(f"ObjectId criado com sucesso: {obj_id}")
                except ImportError as e:
                    print(f"Erro ao importar ObjectId do bson: {e}")
                    # Tentar corrigir o problema com _get_object_size
                    print("Tentando corrigir o problema com _get_object_size...")
                    try:
                        # Verificar se o módulo bson._cbson existe
                        import importlib.util
                        cbson_spec = importlib.util.find_spec("bson._cbson")
                        if cbson_spec:
                            import bson._cbson
                            if hasattr(bson._cbson, '_get_object_size'):
                                print("Função _get_object_size encontrada em bson._cbson!")
                                # Adicionar a função ao módulo bson
                                import bson
                                setattr(bson, '_get_object_size', bson._cbson._get_object_size)
                                print("Função _get_object_size adicionada ao módulo bson!")
                    except Exception as e:
                        print(f"Erro ao tentar corrigir _get_object_size: {e}")
            except ImportError as e:
                print(f"Erro ao importar MongoClient: {e}")
            
            # Verificar a versão do dnspython
            try:
                import dns
                print(f"Versão do dnspython instalada: {dns.__version__ if hasattr(dns, '__version__') else 'desconhecida'}")
            except ImportError as e:
                print(f"Erro ao importar dnspython: {e}")
        except ImportError as e:
            print(f"Erro ao importar pymongo: {e}")
    except subprocess.CalledProcessError as e:
        print(f"Erro ao instalar pymongo[srv]==4.6.1 ou dnspython>=2.0.0: {e}")
    
    print("Script de pré-instalação concluído.")

if __name__ == "__main__":
    main()