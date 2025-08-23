import os
import json
import hashlib
import secrets
import datetime
from typing import Dict, List, Any, Optional
from mongo_config import get_collection, get_database

class AuthManager:
    def __init__(self, data_dir='data'):
        self.data_dir = data_dir
        
        # Inicializa as coleções do MongoDB
        self._init_collections()
    
    def _init_collections(self):
        """Inicializa as coleções do MongoDB"""
        # Coleções principais
        self.escolas_collection = get_collection('escolas')
        self.tokens_collection = get_collection('tokens')
        self.counters_collection = get_collection('counters')
        
        # Inicializa os contadores se não existirem
        if not self.counters_collection.find_one({'_id': 'escola'}):
            self.counters_collection.insert_one({
                '_id': 'escola',
                'seq': 1
            })
    
    def _get_next_id(self, entity_type: str) -> int:
        """Gera o próximo ID para uma entidade usando o padrão de contador do MongoDB"""
        result = self.counters_collection.find_one_and_update(
            {'_id': entity_type},
            {'$inc': {'seq': 1}},
            return_document=True,
            upsert=True
        )
        return result['seq']
    
    def _hash_password(self, password: str) -> str:
        """Gera um hash seguro para a senha"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def _generate_token(self, escola_id: int) -> str:
        """Gera um token de autenticação para a escola"""
        token = secrets.token_hex(32)
        
        # Salva o token no MongoDB
        self.tokens_collection.insert_one({
            'token': token,
            'escola_id': escola_id
        })
        
        return token
    
    def add_escola(self, nome: str, email: str, senha: str, codigo: str = None, endereco: str = None, telefone: str = None, admin_nome: str = None, admin_email: str = None) -> int:
        """Adiciona uma nova escola"""
        # Verifica se já existe escola com esse email
        if self.escolas_collection.find_one({'email': email}):
            raise Exception("Já existe uma escola com esse email")
        
        # Verifica se já existe escola com esse código (se fornecido)
        if codigo and self.escolas_collection.find_one({'codigo': codigo}):
            raise Exception("Já existe uma escola com esse código")
        
        # Gera um código aleatório se não fornecido
        if not codigo:
            codigo = secrets.token_hex(3).upper()
            while self.escolas_collection.find_one({'codigo': codigo}):
                codigo = secrets.token_hex(3).upper()
        
        # Cria a nova escola
        escola_id = self._get_next_id('escola')
        escola = {
            'id': escola_id,
            'nome': nome,
            'email': email,
            'senha_hash': self._hash_password(senha),
            'codigo': codigo,
            'ativo': True,
            'data_cadastro': datetime.datetime.now().isoformat()
        }
        
        # Adiciona campos opcionais se fornecidos
        if endereco:
            escola['endereco'] = endereco
        if telefone:
            escola['telefone'] = telefone
        if admin_nome:
            escola['admin_nome'] = admin_nome
        if admin_email:
            escola['admin_email'] = admin_email
        
        self.escolas_collection.insert_one(escola)
        return escola_id
    
    def get_escola_by_id(self, escola_id: int) -> Dict[str, Any]:
        """Busca escola por ID"""
        escola = self.escolas_collection.find_one({'id': escola_id})
        if escola:
            # Remove o campo senha_hash por segurança
            if 'senha_hash' in escola:
                del escola['senha_hash']
        return escola
    
    def get_escola_by_codigo(self, codigo: str) -> Dict[str, Any]:
        """Busca escola por código"""
        escola = self.escolas_collection.find_one({'codigo': codigo})
        if escola:
            # Remove o campo senha_hash por segurança
            if 'senha_hash' in escola:
                del escola['senha_hash']
        return escola
    
    def get_escola_by_email(self, email: str) -> Dict[str, Any]:
        """Busca escola por email"""
        return self.escolas_collection.find_one({'email': email})
    
    def authenticate(self, email: str, senha: str) -> Optional[str]:
        """Autentica uma escola e retorna um token"""
        escola = self.get_escola_by_email(email)
        
        if not escola:
            return None
        
        senha_hash = self._hash_password(senha)
        if senha_hash != escola.get('senha_hash'):
            return None
        
        # Gera e retorna um token
        return self._generate_token(escola['id'])
    
    def validate_token(self, token: str) -> Optional[int]:
        """Valida um token e retorna o ID da escola"""
        token_doc = self.tokens_collection.find_one({'token': token})
        
        if not token_doc:
            return None
        
        return token_doc.get('escola_id')
    
    def get_escolas(self) -> List[Dict[str, Any]]:
        """Retorna lista de todas as escolas (sem senhas)"""
        escolas = list(self.escolas_collection.find({}))
        
        # Remove o campo senha_hash por segurança
        for escola in escolas:
            if 'senha_hash' in escola:
                del escola['senha_hash']
        
        return escolas