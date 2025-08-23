import sys
import os

# Adiciona o diretório atual ao path do Python para permitir importações relativas
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    # Tenta importar a aplicação Flask do módulo app_mongo
    from app_mongo import app
    print("Aplicação importada com sucesso!")
    print(f"Diretório atual: {os.getcwd()}")
    print(f"Python path: {sys.path}")
except ImportError as e:
    print(f"Erro ao importar a aplicação: {e}")
    print(f"Diretório atual: {os.getcwd()}")
    print(f"Python path: {sys.path}")
    raise

# Necessário para o Gunicorn
if __name__ == "__main__":
    app.run()