#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Script para verificar e corrigir problemas de importação no ambiente do Render

Este script verifica se todos os arquivos necessários estão presentes e se o ambiente
está configurado corretamente para o deploy no Render.
"""

import os
import sys
import importlib

def check_file_exists(file_path):
    """Verifica se um arquivo existe"""
    exists = os.path.isfile(file_path)
    print(f"Verificando {file_path}: {'✓' if exists else '✗'} {'Encontrado' if exists else 'Não encontrado'}")
    return exists

def check_module_imports(module_name):
    """Tenta importar um módulo e verifica se há erros"""
    try:
        importlib.import_module(module_name)
        print(f"Importação de {module_name}: ✓ Sucesso")
        return True
    except ImportError as e:
        print(f"Importação de {module_name}: ✗ Falha - {str(e)}")
        return False

def main():
    """Função principal"""
    print("\n=== Verificação de Arquivos para Deploy no Render ===")
    
    # Adiciona o diretório atual ao path do Python
    current_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, current_dir)
    print(f"Diretório atual: {current_dir}")
    print(f"Python path: {sys.path}")
    
    # Lista de arquivos essenciais
    essential_files = [
        "requirements.txt",
        "Procfile",
        "wsgi.py",
        "app_mongo.py",
        "__init__.py",
        "mongo_config.py",
        "data_manager_mongo.py",
        "auth_manager_mongo.py",
        "utils.py",
        "document_exporter.py"
    ]
    
    # Verifica se os arquivos essenciais existem
    print("\n--- Verificando arquivos essenciais ---")
    missing_files = []
    for file in essential_files:
        file_path = os.path.join(current_dir, file)
        if not check_file_exists(file_path):
            missing_files.append(file)
    
    # Verifica se o __init__.py está configurado corretamente
    print("\n--- Verificando configuração do __init__.py ---")
    init_path = os.path.join(current_dir, "__init__.py")
    if os.path.isfile(init_path):
        with open(init_path, "r") as f:
            init_content = f.read()
        if "sys.path.insert" not in init_content:
            print("⚠️ O arquivo __init__.py não adiciona o diretório atual ao path do Python")
            print("Recomendação: Adicione o seguinte código ao __init__.py:")
            print("""
# Importações explícitas para garantir que os módulos sejam reconhecidos
import os
import sys

# Adiciona o diretório atual ao path do Python
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            """)
    
    # Verifica se o wsgi.py está configurado corretamente
    print("\n--- Verificando configuração do wsgi.py ---")
    wsgi_path = os.path.join(current_dir, "wsgi.py")
    if os.path.isfile(wsgi_path):
        with open(wsgi_path, "r") as f:
            wsgi_content = f.read()
        if "sys.path.insert" not in wsgi_content:
            print("⚠️ O arquivo wsgi.py não adiciona o diretório atual ao path do Python")
            print("Recomendação: Adicione o seguinte código ao wsgi.py:")
            print("""
# Adiciona o diretório atual ao path do Python
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            """)
    
    # Tenta importar os módulos essenciais
    print("\n--- Testando importações ---")
    modules_to_test = [
        "app_mongo",
        "mongo_config",
        "data_manager_mongo",
        "auth_manager_mongo",
        "utils",
        "document_exporter"
    ]
    
    failed_imports = []
    for module in modules_to_test:
        if not check_module_imports(module):
            failed_imports.append(module)
    
    # Resumo
    print("\n=== Resumo da Verificação ===")
    if missing_files:
        print(f"⚠️ Arquivos ausentes: {', '.join(missing_files)}")
    else:
        print("✓ Todos os arquivos essenciais estão presentes")
    
    if failed_imports:
        print(f"⚠️ Módulos com falha na importação: {', '.join(failed_imports)}")
    else:
        print("✓ Todos os módulos foram importados com sucesso")
    
    print("\nPara mais informações sobre como resolver problemas de deploy no Render, consulte o arquivo RENDER_DEPLOY.md")

if __name__ == "__main__":
    main()