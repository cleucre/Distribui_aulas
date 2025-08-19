import csv
import io
from datetime import datetime
from typing import List, Dict, Any

class ReportExporter:
    """Utility class for exporting reports in different formats"""
    
    @staticmethod
    def export_turmas_csv(dados: List[Dict[str, Any]]) -> str:
        """Export turmas report to CSV format"""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow(['Turma', 'Turno', 'Aulas por Semana', 'Disciplina', 'Professor', 'Quantidade de Aulas'])
        
        # Data rows
        for turma_data in dados:
            turma_nome = turma_data['turma_nome']
            turma_turno = turma_data.get('turma_turno', 'Não informado')
            aulas_semana = turma_data['aulas_por_semana']
            
            if turma_data['disciplinas']:
                for disciplina in turma_data['disciplinas']:
                    writer.writerow([
                        turma_nome,
                        turma_turno,
                        aulas_semana,
                        disciplina['disciplina_nome'],
                        disciplina['professor_nome'],
                        disciplina.get('quantidade_aulas', 1)
                    ])
            else:
                writer.writerow([turma_nome, turma_turno, aulas_semana, 'Sem alocações', '', ''])
        
        content = output.getvalue()
        output.close()
        return content
    
    @staticmethod
    def export_professores_csv(dados: List[Dict[str, Any]]) -> str:
        """Export professores report to CSV format"""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow(['Professor', 'Disciplinas Habilitadas', 'Turma', 'Disciplina Lecionada', 'Turno', 'Quantidade de Aulas'])
        
        # Data rows
        for professor_data in dados:
            professor_nome = professor_data['professor_nome']
            disciplinas_hab = ', '.join(professor_data['disciplinas_habilitadas'])
            
            if professor_data['alocacoes']:
                for alocacao in professor_data['alocacoes']:
                    writer.writerow([
                        professor_nome,
                        disciplinas_hab,
                        alocacao['turma_nome'],
                        alocacao['disciplina_nome'],
                        alocacao.get('turma_turno', 'Não informado'),
                        alocacao.get('quantidade_aulas', 1)
                    ])
            else:
                writer.writerow([professor_nome, disciplinas_hab, 'Sem alocações', '', '', ''])
        
        content = output.getvalue()
        output.close()
        return content
    
    @staticmethod
    def export_professor_individual_csv(professor_data: Dict[str, Any]) -> str:
        """Export individual professor report to CSV format"""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header with professor info
        writer.writerow(['Relatório Individual de Professor'])
        writer.writerow(['Professor:', professor_data['professor_nome']])
        writer.writerow(['Data:', datetime.now().strftime('%d/%m/%Y %H:%M')])
        writer.writerow([])  # Empty row
        
        writer.writerow(['Disciplinas Habilitadas:'])
        for disciplina in professor_data['disciplinas_habilitadas']:
            writer.writerow(['', disciplina])
        writer.writerow([])  # Empty row
        
        # Allocations table
        writer.writerow(['Turma', 'Disciplina', 'Turno', 'Quantidade de Aulas'])
        
        total_aulas = 0
        for alocacao in professor_data['alocacoes']:
            quantidade = alocacao.get('quantidade_aulas', 1)
            total_aulas += quantidade
            writer.writerow([
                alocacao['turma_nome'],
                alocacao['disciplina_nome'],
                alocacao.get('turma_turno', 'Não informado'),
                quantidade
            ])
        
        writer.writerow([])  # Empty row
        writer.writerow(['Total de Aulas:', total_aulas])
        writer.writerow(['Total de Turmas:', len(professor_data['alocacoes'])])
        
        content = output.getvalue()
        output.close()
        return content
    
    @staticmethod
    def get_general_summary(dados_turmas: List[Dict[str, Any]], dados_professores: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate general summary statistics"""
        total_turmas = len(dados_turmas)
        total_professores = len(dados_professores)
        
        # Count allocations
        total_alocacoes = 0
        total_aulas_alocadas = 0
        turmas_com_alocacao = 0
        professores_com_alocacao = 0
        
        for turma in dados_turmas:
            if turma['disciplinas']:
                turmas_com_alocacao += 1
                for disciplina in turma['disciplinas']:
                    total_alocacoes += 1
                    total_aulas_alocadas += disciplina.get('quantidade_aulas', 1)
        
        for professor in dados_professores:
            if professor['alocacoes']:
                professores_com_alocacao += 1
        
        # Calculate total possible classes per week
        total_aulas_semana = sum(turma['aulas_por_semana'] for turma in dados_turmas)
        
        return {
            'total_turmas': total_turmas,
            'total_professores': total_professores,
            'total_alocacoes': total_alocacoes,
            'total_aulas_alocadas': total_aulas_alocadas,
            'total_aulas_semana': total_aulas_semana,
            'turmas_com_alocacao': turmas_com_alocacao,
            'professores_com_alocacao': professores_com_alocacao,
            'percentual_turmas_alocadas': round((turmas_com_alocacao / total_turmas * 100) if total_turmas > 0 else 0, 1),
            'percentual_professores_alocados': round((professores_com_alocacao / total_professores * 100) if total_professores > 0 else 0, 1),
            'percentual_aulas_alocadas': round((total_aulas_alocadas / total_aulas_semana * 100) if total_aulas_semana > 0 else 0, 1)
        }

class TurnoManager:
    """Utility class for managing shift information"""
    
    TURNOS = [
        ('manha', 'Manhã'),
        ('tarde', 'Tarde'),
        ('noite', 'Noite'),
        ('integral', 'Integral')
    ]
    
    @staticmethod
    def get_turnos():
        """Get all available shifts"""
        return TurnoManager.TURNOS
    
    @staticmethod
    def get_turno_display(turno_key):
        """Get display name for shift key"""
        for key, display in TurnoManager.TURNOS:
            if key == turno_key:
                return display
        return turno_key

class ValidationUtils:
    """Utility class for data validation"""
    
    @staticmethod
    def validate_quantidade_aulas(quantidade):
        """Validate lesson quantity"""
        try:
            quantidade_int = int(quantidade)
            if quantidade_int < 1 or quantidade_int > 20:
                return False, "Quantidade de aulas deve ser entre 1 e 20"
            return True, quantidade_int
        except (ValueError, TypeError):
            return False, "Quantidade de aulas deve ser um número válido"
    
    @staticmethod
    def validate_turno(turno):
        """Validate shift"""
        valid_turnos = [key for key, _ in TurnoManager.TURNOS]
        if turno not in valid_turnos:
            return False, f"Turno deve ser um dos seguintes: {', '.join(valid_turnos)}"
        return True, turno