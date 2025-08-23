import os
from typing import Dict, List, Any, Optional
from mongo_config import get_collection, get_database

class DataManager:
    def __init__(self, escola_id=None, data_dir='data'):
        self.escola_id = escola_id
        self.data_dir = data_dir
        
        # Inicializa as coleções do MongoDB
        self._init_collections()
    
    def _init_collections(self):
        """Inicializa as coleções do MongoDB"""
        # Coleções principais
        self.professores_collection = get_collection('professores')
        self.disciplinas_collection = get_collection('disciplinas')
        self.turmas_collection = get_collection('turmas')
        self.alocacoes_collection = get_collection('alocacoes')
        self.disciplinas_bloqueadas_collection = get_collection('disciplinas_bloqueadas')
        self.counters_collection = get_collection('counters')
        
        # Inicializa os contadores se não existirem
        if self.counters_collection.count_documents({}) == 0:
            self.counters_collection.insert_one({
                'professor': 1,
                'disciplina': 1,
                'turma': 1
            })
    
    def _get_next_id(self, entity_type: str) -> int:
        """Gera o próximo ID para uma entidade usando o padrão de contador do MongoDB"""
        result = self.counters_collection.find_one_and_update(
            {},
            {'$inc': {entity_type: 1}},
            return_document=True
        )
        return result[entity_type]
    
    # Métodos para Professores
    def get_professores(self) -> List[Dict[str, Any]]:
        """Retorna lista de professores com suas disciplinas"""
        query = {} if self.escola_id is None else {'escola_id': self.escola_id}
        professores = list(self.professores_collection.find(query))
        
        # Converte os documentos para um formato serializável
        for prof in professores:
            if '_id' in prof:
                del prof['_id']
                
            prof['disciplinas_nomes'] = []
            for disc_id in prof.get('disciplinas', []):
                disciplina = self.get_disciplina_by_id(disc_id)
                if disciplina:
                    prof['disciplinas_nomes'].append(disciplina['nome'])
        
        return professores
    
    def add_professor(self, nome: str, disciplinas_ids: List[str]):
        """Adiciona um novo professor"""
        # Verifica se já existe professor com esse nome na mesma escola
        query = {'nome': {'$regex': f'^{nome}$', '$options': 'i'}}
        if self.escola_id is not None:
            query['escola_id'] = self.escola_id
            
        if self.professores_collection.count_documents(query) > 0:
            raise Exception("Já existe um professor com esse nome")
        
        # Converte IDs para inteiros e valida disciplinas
        disciplinas_int = []
        for disc_id in disciplinas_ids:
            try:
                disc_id_int = int(disc_id)
                if not self.get_disciplina_by_id(disc_id_int):
                    raise Exception(f"Disciplina com ID {disc_id_int} não encontrada")
                disciplinas_int.append(disc_id_int)
            except ValueError:
                raise Exception(f"ID de disciplina inválido: {disc_id}")
        
        professor = {
            'id': self._get_next_id('professor'),
            'nome': nome.strip(),
            'disciplinas': disciplinas_int
        }
        
        # Adiciona o ID da escola se estiver definido
        if self.escola_id is not None:
            professor['escola_id'] = self.escola_id
        
        self.professores_collection.insert_one(professor)
    
    def edit_professor(self, professor_id: int, nome: str, disciplinas_ids: List[str]):
        """Edita um professor existente"""
        professor = self.get_professor_by_id(professor_id)
        if not professor:
            raise Exception("Professor não encontrado")
        
        # Verifica se outro professor já tem esse nome na mesma escola
        query = {
            'nome': {'$regex': f'^{nome}$', '$options': 'i'},
            'id': {'$ne': professor_id}
        }
        if self.escola_id is not None:
            query['escola_id'] = self.escola_id
            
        if self.professores_collection.count_documents(query) > 0:
            raise Exception("Já existe outro professor com esse nome")
        
        # Converte IDs para inteiros e valida disciplinas
        disciplinas_int = []
        for disc_id in disciplinas_ids:
            try:
                disc_id_int = int(disc_id)
                if not self.get_disciplina_by_id(disc_id_int):
                    raise Exception(f"Disciplina com ID {disc_id_int} não encontrada")
                disciplinas_int.append(disc_id_int)
            except ValueError:
                raise Exception(f"ID de disciplina inválido: {disc_id}")
        
        # Atualiza o professor
        update_query = {'$set': {'nome': nome.strip(), 'disciplinas': disciplinas_int}}
        self.professores_collection.update_one({'id': professor_id}, update_query)
    
    def delete_professor(self, professor_id: int):
        """Remove um professor e suas alocações"""
        professor = self.get_professor_by_id(professor_id)
        if not professor:
            raise Exception("Professor não encontrado")
        
        # Remove alocações do professor
        self.alocacoes_collection.delete_many({'professor_id': professor_id})
        
        # Remove professor
        self.professores_collection.delete_one({'id': professor_id})
    
    def get_professor_by_id(self, professor_id: int) -> Dict[str, Any]:
        """Busca professor por ID"""
        query = {'id': professor_id}
        if self.escola_id is not None:
            query['escola_id'] = self.escola_id
            
        professor = self.professores_collection.find_one(query)
        if professor and '_id' in professor:
            del professor['_id']
            
        return professor
    
    # Métodos para Disciplinas
    def get_disciplinas(self) -> List[Dict[str, Any]]:
        """Retorna lista de disciplinas"""
        query = {} if self.escola_id is None else {'escola_id': self.escola_id}
        disciplinas = list(self.disciplinas_collection.find(query))
        
        # Converter para formato serializável (remover ObjectId)
        result = []
        for disciplina in disciplinas:
            # Criar uma cópia sem o campo _id
            disc_copy = {k: v for k, v in disciplina.items() if k != '_id'}
            result.append(disc_copy)
        return result
    
    def add_disciplina(self, nome: str):
        """Adiciona uma nova disciplina"""
        # Verifica se já existe disciplina com esse nome na mesma escola
        query = {'nome': {'$regex': f'^{nome}$', '$options': 'i'}}
        if self.escola_id is not None:
            query['escola_id'] = self.escola_id
            
        if self.disciplinas_collection.count_documents(query) > 0:
            raise Exception("Já existe uma disciplina com esse nome")
        
        disciplina = {
            'id': self._get_next_id('disciplina'),
            'nome': nome.strip()
        }
        
        # Adiciona o ID da escola se estiver definido
        if self.escola_id is not None:
            disciplina['escola_id'] = self.escola_id
        
        self.disciplinas_collection.insert_one(disciplina)
    
    def edit_disciplina(self, disciplina_id: int, nome: str):
        """Edita uma disciplina existente"""
        disciplina = self.get_disciplina_by_id(disciplina_id)
        if not disciplina:
            raise Exception("Disciplina não encontrada")
        
        # Verifica se outra disciplina já tem esse nome na mesma escola
        query = {
            'nome': {'$regex': f'^{nome}$', '$options': 'i'},
            'id': {'$ne': disciplina_id}
        }
        if self.escola_id is not None:
            query['escola_id'] = self.escola_id
            
        if self.disciplinas_collection.count_documents(query) > 0:
            raise Exception("Já existe outra disciplina com esse nome")
        
        # Atualiza a disciplina
        update_query = {'$set': {'nome': nome.strip()}}
        self.disciplinas_collection.update_one({'id': disciplina_id}, update_query)
    
    def delete_disciplina(self, disciplina_id: int):
        """Remove uma disciplina e suas alocações"""
        disciplina = self.get_disciplina_by_id(disciplina_id)
        if not disciplina:
            raise Exception("Disciplina não encontrada")
        
        # Remove disciplina dos professores
        self.professores_collection.update_many(
            {'disciplinas': disciplina_id},
            {'$pull': {'disciplinas': disciplina_id}}
        )
        
        # Remove alocações da disciplina
        self.alocacoes_collection.delete_many({'disciplina_id': disciplina_id})
        
        # Remove disciplina
        self.disciplinas_collection.delete_one({'id': disciplina_id})
    
    def get_disciplina_by_id(self, disciplina_id: int) -> Dict[str, Any]:
        """Busca disciplina por ID"""
        query = {'id': disciplina_id}
        if self.escola_id is not None:
            query['escola_id'] = self.escola_id
            
        disciplina = self.disciplinas_collection.find_one(query)
        if disciplina and '_id' in disciplina:
            del disciplina['_id']
            
        return disciplina
    
    # Métodos para Turmas
    def get_turmas(self) -> List[Dict[str, Any]]:
        """Retorna lista de turmas"""
        query = {} if self.escola_id is None else {'escola_id': self.escola_id}
        turmas = list(self.turmas_collection.find(query))
        
        # Converte os documentos para um formato serializável
        for turma in turmas:
            if '_id' in turma:
                del turma['_id']
                
        return turmas
    
    def add_turma(self, nome: str, aulas_por_semana: int, turno: str = 'manha'):
        """Adiciona uma nova turma"""
        # Verifica se já existe turma com esse nome na mesma escola
        query = {'nome': {'$regex': f'^{nome}$', '$options': 'i'}}
        if self.escola_id is not None:
            query['escola_id'] = self.escola_id
            
        if self.turmas_collection.count_documents(query) > 0:
            raise Exception("Já existe uma turma com esse nome")
        
        turma = {
            'id': self._get_next_id('turma'),
            'nome': nome.strip(),
            'aulas_por_semana': aulas_por_semana,
            'turno': turno
        }
        
        # Adiciona o ID da escola se estiver definido
        if self.escola_id is not None:
            turma['escola_id'] = self.escola_id
        
        self.turmas_collection.insert_one(turma)
    
    def edit_turma(self, turma_id: int, nome: str, aulas_por_semana: int, turno: str = 'manha'):
        """Edita uma turma existente"""
        turma = self.get_turma_by_id(turma_id)
        if not turma:
            raise Exception("Turma não encontrada")
        
        # Verifica se outra turma já tem esse nome na mesma escola
        query = {
            'nome': {'$regex': f'^{nome}$', '$options': 'i'},
            'id': {'$ne': turma_id}
        }
        if self.escola_id is not None:
            query['escola_id'] = self.escola_id
            
        if self.turmas_collection.count_documents(query) > 0:
            raise Exception("Já existe outra turma com esse nome")
        
        # Atualiza a turma
        update_query = {
            '$set': {
                'nome': nome.strip(),
                'aulas_por_semana': aulas_por_semana,
                'turno': turno
            }
        }
        self.turmas_collection.update_one({'id': turma_id}, update_query)
    
    def delete_turma(self, turma_id: int):
        """Remove uma turma e suas alocações"""
        turma = self.get_turma_by_id(turma_id)
        if not turma:
            raise Exception("Turma não encontrada")
        
        # Remove alocações da turma
        self.alocacoes_collection.delete_many({'turma_id': turma_id})
        
        # Remove turma
        self.turmas_collection.delete_one({'id': turma_id})
    
    def get_turma_by_id(self, turma_id: int) -> Dict[str, Any]:
        """Busca turma por ID"""
        query = {'id': turma_id}
        if self.escola_id is not None:
            query['escola_id'] = self.escola_id
            
        turma = self.turmas_collection.find_one(query)
        if turma and '_id' in turma:
            del turma['_id']
            
        return turma
    
    # Métodos para Alocações
    def get_alocacoes(self) -> List[Dict[str, Any]]:
        """Retorna lista de alocações com nomes"""
        query = {} if self.escola_id is None else {'escola_id': self.escola_id}
        alocacoes = list(self.alocacoes_collection.find(query))
        
        result = []
        for aloc in alocacoes:
            # Remove o campo _id que não é serializável
            if '_id' in aloc:
                del aloc['_id']
                
            turma = self.get_turma_by_id(aloc['turma_id'])
            disciplina = self.get_disciplina_by_id(aloc['disciplina_id'])
            professor = self.get_professor_by_id(aloc['professor_id'])
            
            if turma and disciplina and professor:
                # Remove os campos _id dos documentos relacionados
                if '_id' in turma:
                    del turma['_id']
                if '_id' in disciplina:
                    del disciplina['_id']
                if '_id' in professor:
                    del professor['_id']
                    
                aloc_copy = aloc.copy()
                aloc_copy['turma_nome'] = turma['nome']
                aloc_copy['disciplina_nome'] = disciplina['nome']
                aloc_copy['professor_nome'] = professor['nome']
                result.append(aloc_copy)
        
        return result
    
    # Métodos para Disciplinas Bloqueadas
    def get_disciplinas_bloqueadas(self, turma_id: int) -> List[int]:
        """Retorna lista de IDs de disciplinas bloqueadas para uma turma"""
        query = {'turma_id': turma_id}
        if self.escola_id is not None:
            query['escola_id'] = self.escola_id
            
        bloqueios = list(self.disciplinas_bloqueadas_collection.find(query))
        return [bloqueio['disciplina_id'] for bloqueio in bloqueios]
    
    def bloquear_disciplina(self, turma_id: int, disciplina_id: int):
        """Bloqueia uma disciplina para uma turma específica"""
        # Verifica se as entidades existem
        if not self.get_turma_by_id(turma_id):
            raise Exception("Turma não encontrada")
        if not self.get_disciplina_by_id(disciplina_id):
            raise Exception("Disciplina não encontrada")
        
        # Verifica se já existe bloqueio
        query = {
            'turma_id': turma_id,
            'disciplina_id': disciplina_id
        }
        if self.escola_id is not None:
            query['escola_id'] = self.escola_id
            
        if self.disciplinas_bloqueadas_collection.count_documents(query) > 0:
            # Já está bloqueada, não faz nada
            return
        
        # Verifica se existe alocação para esta disciplina na turma
        alocacao_query = {
            'turma_id': turma_id,
            'disciplina_id': disciplina_id
        }
        if self.escola_id is not None:
            alocacao_query['escola_id'] = self.escola_id
            
        if self.alocacoes_collection.count_documents(alocacao_query) > 0:
            raise Exception("Não é possível bloquear uma disciplina que já está alocada para a turma")
        
        # Cria o bloqueio
        bloqueio = {
            'turma_id': turma_id,
            'disciplina_id': disciplina_id
        }
        
        # Adiciona o ID da escola se estiver definido
        if self.escola_id is not None:
            bloqueio['escola_id'] = self.escola_id
        
        self.disciplinas_bloqueadas_collection.insert_one(bloqueio)
    
    def desbloquear_disciplina(self, turma_id: int, disciplina_id: int):
        """Remove o bloqueio de uma disciplina para uma turma"""
        query = {
            'turma_id': turma_id,
            'disciplina_id': disciplina_id
        }
        if self.escola_id is not None:
            query['escola_id'] = self.escola_id
            
        self.disciplinas_bloqueadas_collection.delete_one(query)
    
    def is_disciplina_bloqueada(self, turma_id: int, disciplina_id: int) -> bool:
        """Verifica se uma disciplina está bloqueada para uma turma"""
        query = {
            'turma_id': turma_id,
            'disciplina_id': disciplina_id
        }
        if self.escola_id is not None:
            query['escola_id'] = self.escola_id
            
        return self.disciplinas_bloqueadas_collection.count_documents(query) > 0
    
    def add_alocacao(self, turma_id: int, disciplina_id: int, professor_id: int, quantidade_aulas: int = 1):
        """Adiciona uma nova alocação"""
        # Verifica se as entidades existem
        if not self.get_turma_by_id(turma_id):
            raise Exception("Turma não encontrada")
        if not self.get_disciplina_by_id(disciplina_id):
            raise Exception("Disciplina não encontrada")
        
        professor = self.get_professor_by_id(professor_id)
        if not professor:
            raise Exception("Professor não encontrado")
        
        # Verifica se o professor pode lecionar a disciplina
        if disciplina_id not in professor.get('disciplinas', []):
            raise Exception("Professor não está habilitado para esta disciplina")
        
        # Verifica se a disciplina está bloqueada para esta turma
        if self.is_disciplina_bloqueada(turma_id, disciplina_id):
            raise Exception("Esta disciplina está bloqueada para esta turma")
        
        # Verifica se já existe alocação para esta turma/disciplina na mesma escola
        query = {
            'turma_id': turma_id,
            'disciplina_id': disciplina_id
        }
        if self.escola_id is not None:
            query['escola_id'] = self.escola_id
            
        if self.alocacoes_collection.count_documents(query) > 0:
            raise Exception("Já existe uma alocação para esta turma e disciplina")
        
        # Validação da quantidade de aulas
        if quantidade_aulas < 1 or quantidade_aulas > 20:
            raise Exception("Quantidade de aulas deve ser entre 1 e 20")
        
        alocacao = {
            'turma_id': turma_id,
            'disciplina_id': disciplina_id,
            'professor_id': professor_id,
            'quantidade_aulas': quantidade_aulas
        }
        
        # Adiciona o ID da escola se estiver definido
        if self.escola_id is not None:
            alocacao['escola_id'] = self.escola_id
        
        self.alocacoes_collection.insert_one(alocacao)
    
    def delete_alocacao(self, turma_id: int, disciplina_id: int):
        """Remove uma alocação"""
        query = {
            'turma_id': turma_id,
            'disciplina_id': disciplina_id
        }
        if self.escola_id is not None:
            query['escola_id'] = self.escola_id
            
        result = self.alocacoes_collection.delete_one(query)
        if result.deleted_count == 0:
            raise Exception("Alocação não encontrada")
    
    def get_professores_por_disciplina(self, disciplina_id: int) -> List[Dict[str, Any]]:
        """Retorna professores habilitados para uma disciplina"""
        query = {'disciplinas': disciplina_id}
        if self.escola_id is not None:
            query['escola_id'] = self.escola_id
            
        professores = list(self.professores_collection.find(query))
        # Converter para formato serializável (remover ObjectId)
        result = []
        for professor in professores:
            result.append({
                'id': professor['id'],
                'nome': professor['nome']
            })
        return result
    
    # Métodos para Relatórios
    def get_relatorio_turmas(self) -> List[Dict[str, Any]]:
        """Gera relatório de aulas alocadas por turma"""
        relatorio = []
        turmas = self.get_turmas()
        
        for turma in turmas:
            turma_data = {
                'turma_nome': turma['nome'],
                'turma_turno': turma.get('turno', 'manha'),
                'aulas_por_semana': turma['aulas_por_semana'],
                'disciplinas': []
            }
            
            # Busca alocações desta turma
            query = {'turma_id': turma['id']}
            if self.escola_id is not None:
                query['escola_id'] = self.escola_id
                
            alocacoes = list(self.alocacoes_collection.find(query))
            
            for aloc in alocacoes:
                disciplina = self.get_disciplina_by_id(aloc['disciplina_id'])
                professor = self.get_professor_by_id(aloc['professor_id'])
                
                if disciplina and professor:
                    turma_data['disciplinas'].append({
                        'disciplina_nome': disciplina['nome'],
                        'professor_nome': professor['nome'],
                        'quantidade_aulas': aloc.get('quantidade_aulas', 1)
                    })
            
            relatorio.append(turma_data)
        
        return relatorio
    
    def get_relatorio_professores(self) -> List[Dict[str, Any]]:
        """Gera relatório de aulas alocadas por professor"""
        relatorio = []
        professores = self.get_professores()
        
        for professor in professores:
            professor_data = {
                'professor_id': professor['id'],
                'professor_nome': professor['nome'],
                'disciplinas_habilitadas': [],
                'alocacoes': [],
                'total_aulas': 0,
                'total_turmas': 0
            }
            
            # Adiciona disciplinas habilitadas
            for disc_id in professor.get('disciplinas', []):
                disciplina = self.get_disciplina_by_id(disc_id)
                if disciplina:
                    professor_data['disciplinas_habilitadas'].append(disciplina['nome'])
            
            # Busca alocações deste professor
            query = {'professor_id': professor['id']}
            if self.escola_id is not None:
                query['escola_id'] = self.escola_id
                
            alocacoes = list(self.alocacoes_collection.find(query))
            total_aulas = 0
            
            for aloc in alocacoes:
                turma = self.get_turma_by_id(aloc['turma_id'])
                disciplina = self.get_disciplina_by_id(aloc['disciplina_id'])
                
                if turma and disciplina:
                    quantidade = aloc.get('quantidade_aulas', 1)
                    total_aulas += quantidade
                    
                    professor_data['alocacoes'].append({
                        'turma_nome': turma['nome'],
                        'turma_turno': turma.get('turno', 'manha'),
                        'disciplina_nome': disciplina['nome'],
                        'quantidade_aulas': quantidade
                    })
            
            professor_data['total_aulas'] = total_aulas
            professor_data['total_turmas'] = len(professor_data['alocacoes'])
            relatorio.append(professor_data)
        
        return relatorio
    
    def get_relatorio_professor_individual(self, professor_id: int) -> Dict[str, Any]:
        """Gera relatório individual de um professor"""
        professor = self.get_professor_by_id(professor_id)
        if not professor:
            raise Exception("Professor não encontrado")
        
        professor_data = {
            'professor_nome': professor['nome'],
            'professor_id': professor['id'],
            'disciplinas_habilitadas': [],
            'alocacoes': [],
            'total_aulas': 0,
            'total_turmas': 0
        }
        
        # Adiciona disciplinas habilitadas
        for disc_id in professor.get('disciplinas', []):
            disciplina = self.get_disciplina_by_id(disc_id)
            if disciplina:
                professor_data['disciplinas_habilitadas'].append(disciplina['nome'])
        
        # Busca alocações deste professor
        query = {'professor_id': professor['id']}
        if self.escola_id is not None:
            query['escola_id'] = self.escola_id
            
        alocacoes = list(self.alocacoes_collection.find(query))
        total_aulas = 0
        
        for aloc in alocacoes:
            turma = self.get_turma_by_id(aloc['turma_id'])
            disciplina = self.get_disciplina_by_id(aloc['disciplina_id'])
            
            if turma and disciplina:
                quantidade = aloc.get('quantidade_aulas', 1)
                total_aulas += quantidade
                
                professor_data['alocacoes'].append({
                    'turma_nome': turma['nome'],
                    'turma_turno': turma.get('turno', 'manha'),
                    'disciplina_nome': disciplina['nome'],
                    'quantidade_aulas': quantidade
                })
        
        professor_data['total_aulas'] = total_aulas
        professor_data['total_turmas'] = len(professor_data['alocacoes'])
        
        return professor_data
    
    # Métodos para estatísticas
    def get_total_aulas_alocadas(self) -> int:
        """Retorna o total de aulas alocadas"""
        query = {} if self.escola_id is None else {'escola_id': self.escola_id}
        alocacoes = list(self.alocacoes_collection.find(query))
        
        total = 0
        for aloc in alocacoes:
            total += aloc.get('quantidade_aulas', 1)
        
        return total
    
    def get_professores_com_alocacao_completa(self) -> int:
        """Retorna o número de professores com alocação completa"""
        professores = self.get_professores()
        count = 0
        
        for professor in professores:
            query = {'professor_id': professor['id']}
            if self.escola_id is not None:
                query['escola_id'] = self.escola_id
                
            alocacoes = list(self.alocacoes_collection.find(query))
            
            if alocacoes and len(alocacoes) >= 3:  # Considerando 3+ alocações como completa
                count += 1
        
        return count
    
    def get_professores_com_alocacao_parcial(self) -> int:
        """Retorna o número de professores com alocação parcial"""
        professores = self.get_professores()
        count = 0
        
        for professor in professores:
            query = {'professor_id': professor['id']}
            if self.escola_id is not None:
                query['escola_id'] = self.escola_id
                
            alocacoes = list(self.alocacoes_collection.find(query))
            
            if alocacoes and len(alocacoes) < 3:  # Considerando 1-2 alocações como parcial
                count += 1
        
        return count
    
    def get_professores_sem_alocacao(self) -> int:
        """Retorna o número de professores sem alocação"""
        professores = self.get_professores()
        count = 0
        
        for professor in professores:
            query = {'professor_id': professor['id']}
            if self.escola_id is not None:
                query['escola_id'] = self.escola_id
                
            alocacoes = list(self.alocacoes_collection.find(query))
            
            if not alocacoes:
                count += 1
        
        return count