import json
import os
from typing import Dict, List, Any

class DataManager:
    def __init__(self, data_file='school_data.json'):
        self.data_file = data_file
        self.data = self._load_data()
    
    def _load_data(self) -> Dict[str, Any]:
        """Carrega dados do arquivo JSON ou cria estrutura inicial"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        
        # Estrutura inicial dos dados
        return {
            'professores': [],
            'disciplinas': [],
            'turmas': [],
            'alocacoes': [],
            'next_ids': {
                'professor': 1,
                'disciplina': 1,
                'turma': 1
            }
        }
    
    def _save_data(self):
        """Salva dados no arquivo JSON"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except IOError as e:
            raise Exception(f"Erro ao salvar dados: {str(e)}")
    
    def _get_next_id(self, entity_type: str) -> int:
        """Gera o próximo ID para uma entidade"""
        next_id = self.data['next_ids'][entity_type]
        self.data['next_ids'][entity_type] += 1
        return next_id
    
    # Métodos para Professores
    def get_professores(self) -> List[Dict[str, Any]]:
        """Retorna lista de professores com suas disciplinas"""
        professores = []
        for prof in self.data['professores']:
            prof_copy = prof.copy()
            prof_copy['disciplinas_nomes'] = []
            for disc_id in prof['disciplinas']:
                disciplina = self.get_disciplina_by_id(disc_id)
                if disciplina:
                    prof_copy['disciplinas_nomes'].append(disciplina['nome'])
            professores.append(prof_copy)
        return professores
    
    def add_professor(self, nome: str, disciplinas_ids: List[str]):
        """Adiciona um novo professor"""
        # Verifica se já existe professor com esse nome
        for prof in self.data['professores']:
            if prof['nome'].lower() == nome.lower():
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
        
        self.data['professores'].append(professor)
        self._save_data()
    
    def edit_professor(self, professor_id: int, nome: str, disciplinas_ids: List[str]):
        """Edita um professor existente"""
        professor = self.get_professor_by_id(professor_id)
        if not professor:
            raise Exception("Professor não encontrado")
        
        # Verifica se outro professor já tem esse nome
        for prof in self.data['professores']:
            if prof['id'] != professor_id and prof['nome'].lower() == nome.lower():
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
        
        professor['nome'] = nome.strip()
        professor['disciplinas'] = disciplinas_int
        self._save_data()
    
    def delete_professor(self, professor_id: int):
        """Remove um professor e suas alocações"""
        professor = self.get_professor_by_id(professor_id)
        if not professor:
            raise Exception("Professor não encontrado")
        
        # Remove alocações do professor
        self.data['alocacoes'] = [
            aloc for aloc in self.data['alocacoes']
            if aloc['professor_id'] != professor_id
        ]
        
        # Remove professor
        self.data['professores'] = [
            prof for prof in self.data['professores']
            if prof['id'] != professor_id
        ]
        
        self._save_data()
    
    def get_professor_by_id(self, professor_id: int) -> Dict[str, Any]:
        """Busca professor por ID"""
        for professor in self.data['professores']:
            if professor['id'] == professor_id:
                return professor
        return None
    
    # Métodos para Disciplinas
    def get_disciplinas(self) -> List[Dict[str, Any]]:
        """Retorna lista de disciplinas"""
        return self.data['disciplinas']
    
    def add_disciplina(self, nome: str):
        """Adiciona uma nova disciplina"""
        # Verifica se já existe disciplina com esse nome
        for disc in self.data['disciplinas']:
            if disc['nome'].lower() == nome.lower():
                raise Exception("Já existe uma disciplina com esse nome")
        
        disciplina = {
            'id': self._get_next_id('disciplina'),
            'nome': nome.strip()
        }
        
        self.data['disciplinas'].append(disciplina)
        self._save_data()
    
    def edit_disciplina(self, disciplina_id: int, nome: str):
        """Edita uma disciplina existente"""
        disciplina = self.get_disciplina_by_id(disciplina_id)
        if not disciplina:
            raise Exception("Disciplina não encontrada")
        
        # Verifica se outra disciplina já tem esse nome
        for disc in self.data['disciplinas']:
            if disc['id'] != disciplina_id and disc['nome'].lower() == nome.lower():
                raise Exception("Já existe outra disciplina com esse nome")
        
        disciplina['nome'] = nome.strip()
        self._save_data()
    
    def delete_disciplina(self, disciplina_id: int):
        """Remove uma disciplina e suas alocações"""
        disciplina = self.get_disciplina_by_id(disciplina_id)
        if not disciplina:
            raise Exception("Disciplina não encontrada")
        
        # Remove disciplina dos professores
        for professor in self.data['professores']:
            if disciplina_id in professor['disciplinas']:
                professor['disciplinas'].remove(disciplina_id)
        
        # Remove alocações da disciplina
        self.data['alocacoes'] = [
            aloc for aloc in self.data['alocacoes']
            if aloc['disciplina_id'] != disciplina_id
        ]
        
        # Remove disciplina
        self.data['disciplinas'] = [
            disc for disc in self.data['disciplinas']
            if disc['id'] != disciplina_id
        ]
        
        self._save_data()
    
    def get_disciplina_by_id(self, disciplina_id: int) -> Dict[str, Any]:
        """Busca disciplina por ID"""
        for disciplina in self.data['disciplinas']:
            if disciplina['id'] == disciplina_id:
                return disciplina
        return None
    
    # Métodos para Turmas
    def get_turmas(self) -> List[Dict[str, Any]]:
        """Retorna lista de turmas"""
        return self.data['turmas']
    
    def add_turma(self, nome: str, aulas_por_semana: int, turno: str = 'manha'):
        """Adiciona uma nova turma"""
        # Verifica se já existe turma com esse nome
        for turma in self.data['turmas']:
            if turma['nome'].lower() == nome.lower():
                raise Exception("Já existe uma turma com esse nome")
        
        turma = {
            'id': self._get_next_id('turma'),
            'nome': nome.strip(),
            'aulas_por_semana': aulas_por_semana,
            'turno': turno
        }
        
        self.data['turmas'].append(turma)
        self._save_data()
    
    def edit_turma(self, turma_id: int, nome: str, aulas_por_semana: int, turno: str = 'manha'):
        """Edita uma turma existente"""
        turma = self.get_turma_by_id(turma_id)
        if not turma:
            raise Exception("Turma não encontrada")
        
        # Verifica se outra turma já tem esse nome
        for t in self.data['turmas']:
            if t['id'] != turma_id and t['nome'].lower() == nome.lower():
                raise Exception("Já existe outra turma com esse nome")
        
        turma['nome'] = nome.strip()
        turma['aulas_por_semana'] = aulas_por_semana
        turma['turno'] = turno
        self._save_data()
    
    def delete_turma(self, turma_id: int):
        """Remove uma turma e suas alocações"""
        turma = self.get_turma_by_id(turma_id)
        if not turma:
            raise Exception("Turma não encontrada")
        
        # Remove alocações da turma
        self.data['alocacoes'] = [
            aloc for aloc in self.data['alocacoes']
            if aloc['turma_id'] != turma_id
        ]
        
        # Remove turma
        self.data['turmas'] = [
            t for t in self.data['turmas']
            if t['id'] != turma_id
        ]
        
        self._save_data()
    
    def get_turma_by_id(self, turma_id: int) -> Dict[str, Any]:
        """Busca turma por ID"""
        for turma in self.data['turmas']:
            if turma['id'] == turma_id:
                return turma
        return None
    
    # Métodos para Alocações
    def get_alocacoes(self) -> List[Dict[str, Any]]:
        """Retorna lista de alocações com nomes"""
        alocacoes = []
        for aloc in self.data['alocacoes']:
            aloc_copy = aloc.copy()
            
            turma = self.get_turma_by_id(aloc['turma_id'])
            disciplina = self.get_disciplina_by_id(aloc['disciplina_id'])
            professor = self.get_professor_by_id(aloc['professor_id'])
            
            if turma and disciplina and professor:
                aloc_copy['turma_nome'] = turma['nome']
                aloc_copy['disciplina_nome'] = disciplina['nome']
                aloc_copy['professor_nome'] = professor['nome']
                alocacoes.append(aloc_copy)
        
        return alocacoes
    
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
        if disciplina_id not in professor['disciplinas']:
            raise Exception("Professor não está habilitado para esta disciplina")
        
        # Verifica se já existe alocação para esta turma/disciplina
        for aloc in self.data['alocacoes']:
            if aloc['turma_id'] == turma_id and aloc['disciplina_id'] == disciplina_id:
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
        
        self.data['alocacoes'].append(alocacao)
        self._save_data()
    
    def delete_alocacao(self, turma_id: int, disciplina_id: int):
        """Remove uma alocação específica"""
        alocacao_encontrada = False
        
        for i, aloc in enumerate(self.data['alocacoes']):
            if aloc['turma_id'] == turma_id and aloc['disciplina_id'] == disciplina_id:
                del self.data['alocacoes'][i]
                alocacao_encontrada = True
                break
        
        if not alocacao_encontrada:
            raise Exception("Alocação não encontrada")
        
        self._save_data()
    
    def get_professores_por_disciplina(self, disciplina_id: int) -> List[Dict[str, Any]]:
        """Retorna professores habilitados para uma disciplina"""
        professores_habilitados = []
        
        for professor in self.data['professores']:
            if disciplina_id in professor['disciplinas']:
                professores_habilitados.append({
                    'id': professor['id'],
                    'nome': professor['nome']
                })
        
        return professores_habilitados
    
    # Métodos para Relatórios
    def get_relatorio_turmas(self) -> List[Dict[str, Any]]:
        """Gera relatório de aulas alocadas por turma"""
        relatorio = []
        
        for turma in self.data['turmas']:
            turma_data = {
                'turma_nome': turma['nome'],
                'turma_turno': turma.get('turno', 'manha'),
                'aulas_por_semana': turma['aulas_por_semana'],
                'disciplinas': []
            }
            
            # Busca alocações desta turma
            for aloc in self.data['alocacoes']:
                if aloc['turma_id'] == turma['id']:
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
        """Gera relatório de professores e suas alocações"""
        relatorio = []
        
        for professor in self.data['professores']:
            professor_data = {
                'professor_id': professor['id'],
                'professor_nome': professor['nome'],
                'disciplinas_habilitadas': [],
                'alocacoes': []
            }
            
            # Disciplinas habilitadas
            for disc_id in professor['disciplinas']:
                disciplina = self.get_disciplina_by_id(disc_id)
                if disciplina:
                    professor_data['disciplinas_habilitadas'].append(disciplina['nome'])
            
            # Alocações do professor
            for aloc in self.data['alocacoes']:
                if aloc['professor_id'] == professor['id']:
                    turma = self.get_turma_by_id(aloc['turma_id'])
                    disciplina = self.get_disciplina_by_id(aloc['disciplina_id'])
                    
                    if turma and disciplina:
                        professor_data['alocacoes'].append({
                            'turma_nome': turma['nome'],
                            'turma_turno': turma.get('turno', 'manha'),
                            'disciplina_nome': disciplina['nome'],
                            'quantidade_aulas': aloc.get('quantidade_aulas', 1)
                        })
            
            relatorio.append(professor_data)
        
        return relatorio
    
    def get_relatorio_professor_individual(self, professor_id: int) -> Dict[str, Any]:
        """Gera relatório individual de um professor"""
        professor = self.get_professor_by_id(professor_id)
        if not professor:
            raise Exception("Professor não encontrado")
        
        professor_data = {
            'professor_id': professor['id'],
            'professor_nome': professor['nome'],
            'disciplinas_habilitadas': [],
            'alocacoes': [],
            'total_aulas': 0,
            'total_turmas': 0
        }
        
        # Disciplinas habilitadas
        for disc_id in professor['disciplinas']:
            disciplina = self.get_disciplina_by_id(disc_id)
            if disciplina:
                professor_data['disciplinas_habilitadas'].append(disciplina['nome'])
        
        # Alocações do professor
        total_aulas = 0
        for aloc in self.data['alocacoes']:
            if aloc['professor_id'] == professor['id']:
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
