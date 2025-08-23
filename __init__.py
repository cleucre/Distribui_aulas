# Este arquivo torna o diretório um pacote Python
# Necessário para que o Render possa importar os módulos corretamente

# Importações explícitas para garantir que os módulos sejam reconhecidos
import os
import sys

# Adiciona o diretório atual ao path do Python
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Exporta os módulos principais
__all__ = ['app_mongo', 'data_manager_mongo', 'auth_manager_mongo', 'mongo_config', 'utils', 'document_exporter']