# Instruções para Deploy no Render

## Arquivos Necessários

Certifique-se de que os seguintes arquivos estão presentes no seu repositório GitHub:

1. `setup.py` - Configuração do pacote Python com todas as dependências
2. `Procfile` - Contém o comando para iniciar a aplicação (`web: gunicorn wsgi:app`)
3. `wsgi.py` - Arquivo de configuração WSGI que importa a aplicação Flask
4. `app_mongo.py` - Arquivo principal da aplicação Flask
5. `__init__.py` - Arquivo que torna o diretório um pacote Python
6. `mongo_config.py` - Configuração da conexão com o MongoDB
7. `data_manager_mongo.py` - Gerenciador de dados do MongoDB
8. `auth_manager_mongo.py` - Gerenciador de autenticação
9. `utils.py` - Utilitários da aplicação
10. `document_exporter.py` - Exportador de documentos
11. `MANIFEST.in` - Lista de arquivos a serem incluídos no pacote
12. `__main__.py` - Permite que o pacote seja executado como um módulo

**Nota**: O arquivo `requirements.txt` não é obrigatório se você estiver usando o `setup.py` para gerenciar as dependências.

## Configuração no Render

1. Crie uma nova conta ou faça login no [Render](https://render.com/)
2. Clique em "New +" e selecione "Web Service"
3. Conecte seu repositório GitHub
4. Configure o serviço:
   - **Nome**: Escolha um nome para seu serviço
   - **Runtime**: Python 3
   - **Build Command**: `python pre_install.py && pip install -e .`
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

Certifique-se de que o comando de build no Render use apenas a instalação do pacote via setup.py:

```
pip install -e .
```

Esta abordagem é mais confiável, pois não depende do arquivo `requirements.txt` e instala todas as dependências listadas no `setup.py`.

### Outros Problemas Comuns

#### Erro: ImportError: cannot import name '_get_object_size' from 'bson'

Este erro ocorre quando há um conflito entre o pacote `bson` instalado separadamente e o módulo `bson` que vem com o pacote `pymongo`. De acordo com a documentação oficial do PyMongo, nunca se deve instalar o pacote `bson` do PyPI, pois o PyMongo já vem com seu próprio pacote `bson` interno.

**Nota importante para Python 3.13**: Este erro é particularmente comum no Python 3.13, onde pode haver incompatibilidades entre o pacote `bson` e o módulo interno do `pymongo`. O problema pode persistir mesmo após a desinstalação do pacote via pip, devido a arquivos residuais.

Para resolver:

1. Remova a dependência separada do `bson` do seu `setup.py` e `requirements.txt`
2. Certifique-se de usar apenas o `pymongo[srv]` com uma versão específica (recomendamos 4.6.1 ou superior)
3. Nunca instale o pacote `bson` separadamente, pois ele já está incluído no `pymongo`
4. Use o script de pré-instalação aprimorado para remover completamente o pacote `bson` antes de instalar o `pymongo`
5. Se estiver usando Python 3.9 ou superior, certifique-se de usar uma versão compatível do PyMongo (4.0 ou superior)
6. Para Python 3.13 especificamente, pode ser necessário remover manualmente os diretórios residuais do pacote `bson` e resolver o problema específico do `_get_object_size`
7. Se estiver usando `email-validator`, certifique-se de que a versão do `dnspython` seja compatível (>=2.0.0)

Exemplo de configuração correta no `setup.py`:
```python
install_requires=[
    # outras dependências...
    "pymongo[srv]==4.6.1",
```

#### Script de Pré-instalação Aprimorado para Python 3.13

Para garantir que não haja conflitos entre o pacote `bson` e o `pymongo`, especialmente no Python 3.13, criamos um script de pré-instalação aprimorado que remove completamente o pacote `bson` antes de instalar as dependências. Este script remove não apenas o pacote via pip, mas também quaisquer diretórios residuais que possam estar causando conflitos. O script deve ser incluído na raiz do seu repositório.

Crie um arquivo `pre_install.py` com o seguinte conteúdo:

```python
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
```

Este script aprimorado:

1. Exibe a versão do Python em uso para diagnóstico
2. Remove o pacote `bson` via pip
3. Remove manualmente quaisquer diretórios residuais do `bson` nos site-packages
4. Verifica a versão atual do pymongo (se instalado)
5. Instala explicitamente a versão 4.6.1 do pymongo[srv], que é compatível com Python 3.13

Certifique-se de atualizar o comando de build no Render para executar este script antes de instalar as dependências:

```
python pre_install.py && pip install -e .
```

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

#### Erro: Could not open requirements file: No such file or directory: 'requirements.txt'

Se você encontrar este erro no Render, significa que o arquivo `requirements.txt` não está sendo encontrado no repositório. Existem duas soluções:

1. **Solução recomendada**: Modificar o comando de build para usar apenas o `setup.py`:
   - Vá para as configurações do seu serviço no Render
   - Altere o Build Command para: `pip install -e .`
   - Esta abordagem usa apenas o `setup.py` para instalar todas as dependências

2. **Solução alternativa**: Garantir que o arquivo `requirements.txt` esteja presente no repositório:
   - Verifique se o arquivo foi adicionado ao repositório com `git add requirements.txt`
   - Verifique se o arquivo foi commitado com `git commit -m "Add requirements.txt"`
   - Verifique se o arquivo foi enviado para o GitHub com `git push`

#### Erro: Falha ao instalar dependências

Se o Render estiver tendo problemas para instalar as dependências, verifique:

1. Se todas as dependências listadas no `setup.py` são compatíveis com a versão do Python usada no Render
2. Se há dependências que requerem bibliotecas de sistema que não estão disponíveis no Render
3. Se há conflitos de dependências entre pacotes

- Certifique-se de que todos os arquivos estão com o nome correto e no local correto
- Verifique se o `requirements.txt` inclui todas as dependências necessárias
- Verifique os logs do Render para identificar erros específicos

#### Erro: ResolutionImpossible - Conflito de dependências

Este erro ocorre quando o pip não consegue resolver conflitos entre as versões de dependências. Um exemplo comum é o conflito entre `dnspython` e `email-validator`:

```
The user requested dnspython==1.16.0
email-validator 2.2.0 depends on dnspython>=2.0.0
ERROR: ResolutionImpossible: for help visit https://pip.pypa.io/en/latest/topics/dependency-resolution/#dealing-with-dependency-conflicts
```

Para resolver:

1. Atualize a versão do `dnspython` no seu `requirements.txt` e `setup.py` para `dnspython>=2.0.0`
2. Remova versões específicas de pacotes que estão causando conflitos
3. Use o script de pré-instalação para garantir que as versões corretas sejam instaladas:

```python
# No script pre_install.py
subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "dnspython>=2.0.0"])
```

4. Se estiver usando `email-validator`, certifique-se de que a versão do `dnspython` seja compatível (>=2.0.0)