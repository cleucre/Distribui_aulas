# Este arquivo permite que o pacote seja executado como um módulo
# Por exemplo: python -m LocalDocChat

import sys
import os

# Adiciona o diretório atual ao path do Python
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Importa a aplicação Flask
from app_mongo import app

if __name__ == "__main__":
    app.run()