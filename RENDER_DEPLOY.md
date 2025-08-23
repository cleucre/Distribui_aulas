# Instruções para Deploy no Render

## Arquivos Necessários

Certifique-se de que os seguintes arquivos estão presentes no seu repositório GitHub:

1. `requirements.txt` - Lista todas as dependências do projeto
2. `Procfile` - Contém o comando para iniciar a aplicação (`web: gunicorn wsgi:app`)
3. `wsgi.py` - Arquivo de configuração WSGI que importa a aplicação Flask
4. `app_mongo.py` - Arquivo principal da aplicação Flask
5. `__init__.py` - Arquivo que torna o diretório um pacote Python
6. `mongo_config.py` - Configuração da conexão com o MongoDB
7. `data_manager_mongo.py` - Gerenciador de dados do MongoDB
8. `auth_manager_mongo.py` - Gerenciador de autenticação
9. `utils.py` - Utilitários da aplicação
10. `document_exporter.py` - Exportador de documentos
11. `setup.py` - Configuração do pacote Python para instalação
12. `MANIFEST.in` - Lista de arquivos a serem incluídos no pacote
13. `__main__.py` - Permite que o pacote seja executado como um módulo

## Configuração no Render

1. Crie uma nova conta ou faça login no [Render](https://render.com/)
2. Clique em "New +" e selecione "Web Service"
3. Conecte seu repositório GitHub
4. Configure o serviço:
   - **Nome**: Escolha um nome para seu serviço
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt && pip install -e .`
   - **Start Command**: `gunicorn wsgi:app`
   - **Plano**: Free (ou outro de sua escolha)

5. Configure as variáveis de ambiente necessárias (se aplicável):
   - `SESSION_SECRET`: Uma chave secreta para sessões
   - Outras variáveis específicas do seu aplicativo

## Solução de Problemas

### Erro: ModuleNotFoundError: No module named 'app_mongo'

Se você encontrar este erro, verifique:

1. Se o arquivo `app_mongo.py` está presente no repositório
2. Se o arquivo `__init__.py` está presente na raiz do projeto e contém o código necessário para adicionar o diretório ao path do Python
3. Se o arquivo `wsgi.py` está configurado corretamente para adicionar o diretório atual ao path do Python
4. Se todos os arquivos de dependência estão presentes no repositório (mongo_config.py, data_manager_mongo.py, etc.)
5. Se o arquivo `setup.py` está configurado corretamente para incluir todos os módulos necessários
6. Se o arquivo `MANIFEST.in` inclui todos os arquivos estáticos e templates
7. Se o arquivo `__main__.py` está presente para permitir que o pacote seja executado como um módulo

#### Solução 1: Atualizar o arquivo __init__.py

Certifique-se de que o arquivo `__init__.py` na raiz do projeto contenha o seguinte código:

```python
# Este arquivo torna o diretório um pacote Python
# Necessário para que o Render possa importar os módulos corretamente

# Importações explícitas para garantir que os módulos sejam reconhecidos
import os
import sys

# Adiciona o diretório atual ao path do Python
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Exporta os módulos principais
__all__ = ['app_mongo', 'data_manager_mongo', 'auth_manager_mongo', 'mongo_config', 'utils', 'document_exporter']
```

#### Solução 2: Verificar o arquivo wsgi.py

Certifique-se de que o arquivo `wsgi.py` contenha o seguinte código com diagnóstico adicional:

```python
import sys
import os

# Adiciona o diretório atual ao path do Python
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)
print(f"Diretório atual adicionado ao path: {current_dir}")
print(f"Path do Python: {sys.path}")

# Tenta importar o módulo app_mongo
try:
    # Importa a aplicação Flask
    from app_mongo import app
    print("Módulo app_mongo importado com sucesso!")
except ImportError as e:
    print(f"Erro ao importar app_mongo: {e}")
    # Lista os arquivos no diretório atual
    print(f"Arquivos no diretório atual: {os.listdir(current_dir)}")
    raise

if __name__ == "__main__":
    app.run()
```

#### Solução 3: Adicionar arquivo __main__.py

Crie um arquivo `__main__.py` na raiz do projeto com o seguinte conteúdo:

```python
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
```

Este arquivo permite que o pacote seja executado como um módulo, o que pode ajudar a resolver problemas de importação.

#### Solução 4: Verificar a estrutura do repositório

Certifique-se de que todos os arquivos necessários estão presentes no repositório e que não há problemas de maiúsculas/minúsculas nos nomes dos arquivos. O Render é sensível a maiúsculas/minúsculas, então `App_mongo.py` e `app_mongo.py` são considerados arquivos diferentes.

#### Solução 5: Utilizar setup.py para instalação do pacote

Crie um arquivo `setup.py` na raiz do projeto com o seguinte conteúdo:

```python
from setuptools import setup, find_packages

# Configuração para instalação no Render
setup(
    name="LocalDocChat",
    version="1.0",
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        "flask",
        "flask-sqlalchemy",
        "gunicorn",
        "psycopg2-binary",
        "python-docx",
        "reportlab",
        "weasyprint",
        "pymongo[srv]",
        "python-dateutil",
        "email-validator",
        "bson"
    ],
    py_modules=[
        "app_mongo",
        "data_manager_mongo",
        "auth_manager_mongo",
        "mongo_config",
        "utils",
        "document_exporter",
        "wsgi"
    ],
)
```

E crie um arquivo `MANIFEST.in` para incluir arquivos estáticos e templates:

```
include *.py
include *.txt
include *.md
include Procfile
recursive-include templates *
recursive-include static *
recursive-include instance *
```

Certifique-se de que o comando de build no Render inclua a instalação do pacote:

```
pip install -r requirements.txt && pip install -e .
```

### Outros Problemas Comuns

#### Erro: ModuleNotFoundError para outros módulos

Se você encontrar erros de importação para outros módulos além do `app_mongo`, verifique se todos os arquivos de dependência estão presentes no repositório. Certifique-se de que os seguintes arquivos estão presentes:

- `mongo_config.py`
- `data_manager_mongo.py`
- `auth_manager_mongo.py`
- `utils.py`
- `document_exporter.py`

#### Erro: Falha na conexão com o MongoDB

Se a aplicação estiver tendo problemas para se conectar ao MongoDB, verifique:

1. Se a string de conexão no arquivo `mongo_config.py` está correta
2. Se o endereço IP do Render está na lista de IPs permitidos no MongoDB Atlas
3. Se as credenciais do MongoDB estão corretas

#### Erro: Falha ao instalar dependências

Se o Render estiver tendo problemas para instalar as dependências, verifique:

1. Se o arquivo `requirements.txt` está presente e correto
2. Se todas as dependências listadas são compatíveis com a versão do Python usada no Render
3. Se há dependências que requerem bibliotecas de sistema que não estão disponíveis no Render

- Certifique-se de que todos os arquivos estão com o nome correto e no local correto
- Verifique se o `requirements.txt` inclui todas as dependências necessárias
- Verifique os logs do Render para identificar erros específicos