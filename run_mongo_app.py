import os
import sys
from app_mongo import app

def main():
    print("Iniciando aplicação com MongoDB...")
    
    # Inicia a aplicação Flask
    app.run(debug=True)

if __name__ == "__main__":
    main()