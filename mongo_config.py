from pymongo import MongoClient

# Configuração de conexão com o MongoDB Atlas
MONGO_URI = "mongodb+srv://cleuderrodrigo:5ca7zhGEJVIrXHVl@cluster0.m7smjce.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"

# Função para obter uma conexão com o MongoDB
def get_mongo_client():
    return MongoClient(MONGO_URI)

# Função para obter o banco de dados principal
def get_database():
    client = get_mongo_client()
    return client.alocacao_aulas

# Função para obter uma coleção específica
def get_collection(collection_name):
    db = get_database()
    return db[collection_name]

# Função para migrar dados de JSON para MongoDB
def migrate_json_to_mongodb(json_data, collection_name):
    collection = get_collection(collection_name)
    
    # Se for uma lista, insere vários documentos
    if isinstance(json_data, list):
        if json_data:  # Verifica se a lista não está vazia
            collection.insert_many(json_data)
    # Se for um dicionário, insere um único documento
    elif isinstance(json_data, dict):
        collection.insert_one(json_data)
    
    return True

# Função para inicializar o MongoDB
def init_mongo():
    """Inicializa a conexão com o MongoDB e cria as coleções necessárias se não existirem"""
    client = get_mongo_client()
    db = get_database()
    
    # Lista de coleções que devem existir
    collections = [
        'escolas',
        'usuarios',
        'tokens',
        'professores',
        'disciplinas',
        'turmas',
        'alocacoes',
        'disciplinas_bloqueadas',
        'contadores'
    ]
    
    # Cria as coleções se não existirem
    existing_collections = db.list_collection_names()
    for collection in collections:
        if collection not in existing_collections:
            db.create_collection(collection)
            
            # Inicializa contadores se for a coleção de contadores
            if collection == 'contadores':
                db.contadores.insert_one({
                    'nome': 'escola_id',
                    'valor': 1
                })
                db.contadores.insert_one({
                    'nome': 'usuario_id',
                    'valor': 1
                })
                db.contadores.insert_one({
                    'nome': 'professor_id',
                    'valor': 1
                })
                db.contadores.insert_one({
                    'nome': 'disciplina_id',
                    'valor': 1
                })
                db.contadores.insert_one({
                    'nome': 'turma_id',
                    'valor': 1
                })
                db.contadores.insert_one({
                    'nome': 'alocacao_id',
                    'valor': 1
                })
    
    return client
