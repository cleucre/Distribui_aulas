from auth_manager_mongo import AuthManager
from mongo_config import init_mongo

def create_default_superadmin():
    # Inicializa a conexão com o MongoDB
    init_mongo()
    
    # Cria uma instância do AuthManager para MongoDB
    auth_manager = AuthManager()
    
    # Verifica se já existe um superadmin
    usuarios_collection = auth_manager.escolas_collection.database.usuarios
    superadmin_exists = usuarios_collection.find_one({'perfil': 'superadmin'}) is not None
    
    if not superadmin_exists:
        try:
            # Cria um superadmin padrão
            # Gera um ID para o usuário
            usuario_id = auth_manager._get_next_id('usuario')
            
            # Cria o documento do superadmin
            superadmin = {
                'id': usuario_id,
                'nome': "Administrador Geral",
                'email': "admin@sistema.com",
                'senha_hash': auth_manager._hash_password("admin123_nte"),
                'perfil': 'superadmin'
            }
            
            # Insere o superadmin na coleção de usuários
            usuarios_collection.insert_one(superadmin)
            
            print(f"Superadmin criado com sucesso: {superadmin['email']}")
            print("IMPORTANTE: Altere a senha após o primeiro login!")
        except Exception as e:
            print(f"Erro ao criar superadmin: {str(e)}")
    else:
        print("Um superadmin já existe no sistema.")

if __name__ == "__main__":
    create_default_superadmin()