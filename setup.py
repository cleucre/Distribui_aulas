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

# Fim da configuração para o Render