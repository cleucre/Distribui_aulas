import os
import logging
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, make_response
from data_manager import DataManager
from utils import ReportExporter
from document_exporter import DocumentExporter

# Configure logging
logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev_secret_key_for_local_development")

# Initialize data manager
data_manager = DataManager()

@app.route('/')
def index():
    return render_template('index.html')

# Rotas para Professores
@app.route('/professores')
def professores():
    professores = data_manager.get_professores()
    disciplinas = data_manager.get_disciplinas()
    return render_template('professores.html', professores=professores, disciplinas=disciplinas)

@app.route('/professores/add', methods=['POST'])
def add_professor():
    nome = request.form.get('nome')
    disciplinas_ids = request.form.getlist('disciplinas')
    
    if not nome:
        flash('Nome do professor é obrigatório', 'error')
        return redirect(url_for('professores'))
    
    if not disciplinas_ids:
        flash('Pelo menos uma disciplina deve ser selecionada', 'error')
        return redirect(url_for('professores'))
    
    try:
        data_manager.add_professor(nome, disciplinas_ids)
        flash('Professor adicionado com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao adicionar professor: {str(e)}', 'error')
    
    return redirect(url_for('professores'))

@app.route('/professores/edit/<int:professor_id>', methods=['POST'])
def edit_professor(professor_id):
    nome = request.form.get('nome')
    disciplinas_ids = request.form.getlist('disciplinas')
    
    if not nome:
        flash('Nome do professor é obrigatório', 'error')
        return redirect(url_for('professores'))
    
    if not disciplinas_ids:
        flash('Pelo menos uma disciplina deve ser selecionada', 'error')
        return redirect(url_for('professores'))
    
    try:
        data_manager.edit_professor(professor_id, nome, disciplinas_ids)
        flash('Professor atualizado com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao atualizar professor: {str(e)}', 'error')
    
    return redirect(url_for('professores'))

@app.route('/professores/delete/<int:professor_id>', methods=['POST'])
def delete_professor(professor_id):
    try:
        data_manager.delete_professor(professor_id)
        flash('Professor removido com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao remover professor: {str(e)}', 'error')
    
    return redirect(url_for('professores'))

# Rotas para Disciplinas
@app.route('/disciplinas')
def disciplinas():
    disciplinas = data_manager.get_disciplinas()
    return render_template('disciplinas.html', disciplinas=disciplinas)

@app.route('/disciplinas/add', methods=['POST'])
def add_disciplina():
    nome = request.form.get('nome')
    
    if not nome:
        flash('Nome da disciplina é obrigatório', 'error')
        return redirect(url_for('disciplinas'))
    
    try:
        data_manager.add_disciplina(nome)
        flash('Disciplina adicionada com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao adicionar disciplina: {str(e)}', 'error')
    
    return redirect(url_for('disciplinas'))

@app.route('/disciplinas/edit/<int:disciplina_id>', methods=['POST'])
def edit_disciplina(disciplina_id):
    nome = request.form.get('nome')
    
    if not nome:
        flash('Nome da disciplina é obrigatório', 'error')
        return redirect(url_for('disciplinas'))
    
    try:
        data_manager.edit_disciplina(disciplina_id, nome)
        flash('Disciplina atualizada com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao atualizar disciplina: {str(e)}', 'error')
    
    return redirect(url_for('disciplinas'))

@app.route('/disciplinas/delete/<int:disciplina_id>', methods=['POST'])
def delete_disciplina(disciplina_id):
    try:
        data_manager.delete_disciplina(disciplina_id)
        flash('Disciplina removida com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao remover disciplina: {str(e)}', 'error')
    
    return redirect(url_for('disciplinas'))

# Rotas para Turmas
@app.route('/turmas')
def turmas():
    turmas = data_manager.get_turmas()
    turnos = TurnoManager.get_turnos()
    return render_template('turmas.html', turmas=turmas, turnos=turnos)

@app.route('/turmas/add', methods=['POST'])
def add_turma():
    nome = request.form.get('nome')
    aulas_por_semana = request.form.get('aulas_por_semana')
    turno = request.form.get('turno', 'manha')
    
    if not nome:
        flash('Nome da turma é obrigatório', 'error')
        return redirect(url_for('turmas'))
    
    if not aulas_por_semana or not aulas_por_semana.isdigit() or int(aulas_por_semana) <= 0:
        flash('Quantidade de aulas por semana deve ser um número positivo', 'error')
        return redirect(url_for('turmas'))
    
    # Validate turno
    valid, error_msg = ValidationUtils.validate_turno(turno)
    if not valid:
        flash(error_msg, 'error')
        return redirect(url_for('turmas'))
    
    try:
        data_manager.add_turma(nome, int(aulas_por_semana), turno)
        flash('Turma adicionada com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao adicionar turma: {str(e)}', 'error')
    
    return redirect(url_for('turmas'))

@app.route('/turmas/edit/<int:turma_id>', methods=['POST'])
def edit_turma(turma_id):
    nome = request.form.get('nome')
    aulas_por_semana = request.form.get('aulas_por_semana')
    turno = request.form.get('turno', 'manha')
    
    if not nome:
        flash('Nome da turma é obrigatório', 'error')
        return redirect(url_for('turmas'))
    
    if not aulas_por_semana or not aulas_por_semana.isdigit() or int(aulas_por_semana) <= 0:
        flash('Quantidade de aulas por semana deve ser um número positivo', 'error')
        return redirect(url_for('turmas'))
    
    # Validate turno
    valid, error_msg = ValidationUtils.validate_turno(turno)
    if not valid:
        flash(error_msg, 'error')
        return redirect(url_for('turmas'))
    
    try:
        data_manager.edit_turma(turma_id, nome, int(aulas_por_semana), turno)
        flash('Turma atualizada com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao atualizar turma: {str(e)}', 'error')
    
    return redirect(url_for('turmas'))

@app.route('/turmas/delete/<int:turma_id>', methods=['POST'])
def delete_turma(turma_id):
    try:
        data_manager.delete_turma(turma_id)
        flash('Turma removida com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao remover turma: {str(e)}', 'error')
    
    return redirect(url_for('turmas'))

# Rotas para Alocação
@app.route('/alocacao')
def alocacao():
    turmas = data_manager.get_turmas()
    disciplinas = data_manager.get_disciplinas()
    alocacoes = data_manager.get_alocacoes()
    return render_template('alocacao.html', turmas=turmas, disciplinas=disciplinas, alocacoes=alocacoes)

@app.route('/alocacao/professores/<int:disciplina_id>')
def get_professores_por_disciplina(disciplina_id):
    professores = data_manager.get_professores_por_disciplina(disciplina_id)
    return jsonify(professores)

@app.route('/alocacao/add', methods=['POST'])
def add_alocacao():
    turma_id = request.form.get('turma_id')
    disciplina_id = request.form.get('disciplina_id')
    professor_id = request.form.get('professor_id')
    quantidade_aulas = request.form.get('quantidade_aulas', '1')
    
    if not all([turma_id, disciplina_id, professor_id]):
        flash('Todos os campos são obrigatórios', 'error')
        return redirect(url_for('alocacao'))
    
    # Validate lesson quantity
    valid, result = ValidationUtils.validate_quantidade_aulas(quantidade_aulas)
    if not valid:
        flash(result, 'error')
        return redirect(url_for('alocacao'))
    
    try:
        data_manager.add_alocacao(int(turma_id), int(disciplina_id), int(professor_id), result)
        flash('Alocação realizada com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao realizar alocação: {str(e)}', 'error')
    
    return redirect(url_for('alocacao'))

@app.route('/alocacao/delete', methods=['POST'])
def delete_alocacao():
    turma_id = request.form.get('turma_id')
    disciplina_id = request.form.get('disciplina_id')
    
    if not all([turma_id, disciplina_id]):
        flash('Parâmetros inválidos', 'error')
        return redirect(url_for('alocacao'))
    
    try:
        data_manager.delete_alocacao(int(turma_id), int(disciplina_id))
        flash('Alocação removida com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao remover alocação: {str(e)}', 'error')
    
    return redirect(url_for('alocacao'))

# Rotas para Relatórios
@app.route('/relatorios')
def relatorios():
    return render_template('relatorios.html')

@app.route('/relatorios/turmas')
def relatorio_turmas():
    dados = data_manager.get_relatorio_turmas()
    return render_template('relatorio_turmas.html', dados=dados)

@app.route('/relatorios/professores')
def relatorio_professores():
    dados = data_manager.get_relatorio_professores()
    return render_template('relatorio_professores.html', dados=dados)

@app.route('/relatorios/professor/<int:professor_id>')
def relatorio_professor_individual(professor_id):
    try:
        dados = data_manager.get_relatorio_professor_individual(professor_id)
        return render_template('relatorio_professor_individual.html', dados=dados)
    except Exception as e:
        flash(f'Erro ao gerar relatório: {str(e)}', 'error')
        return redirect(url_for('relatorios'))

# PDF/DOC Export routes
@app.route('/export/professor/<int:professor_id>/pdf')
def export_professor_pdf(professor_id):
    try:
        dados = data_manager.get_relatorio_professor_individual(professor_id)
        pdf_content = DocumentExporter.export_professor_pdf(dados)
        
        response = make_response(pdf_content)
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename=relatorio_{dados["professor_nome"].replace(" ", "_")}.pdf'
        return response
    except Exception as e:
        flash(f'Erro ao exportar PDF: {str(e)}', 'error')
        return redirect(url_for('relatorio_professores'))

@app.route('/export/professor/<int:professor_id>/docx')
def export_professor_docx(professor_id):
    try:
        dados = data_manager.get_relatorio_professor_individual(professor_id)
        docx_content = DocumentExporter.export_professor_docx(dados)
        
        response = make_response(docx_content)
        response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        response.headers['Content-Disposition'] = f'attachment; filename=relatorio_{dados["professor_nome"].replace(" ", "_")}.docx'
        return response
    except Exception as e:
        flash(f'Erro ao exportar DOCX: {str(e)}', 'error')
        return redirect(url_for('relatorio_professores'))

@app.route('/export/professores/pdf')
def export_all_professors_pdf():
    try:
        dados = data_manager.get_relatorio_professores()
        pdf_content = DocumentExporter.export_all_professors_pdf(dados)
        
        response = make_response(pdf_content)
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = 'attachment; filename=relatorio_geral_professores.pdf'
        return response
    except Exception as e:
        flash(f'Erro ao exportar PDF: {str(e)}', 'error')
        return redirect(url_for('relatorio_professores'))

# Export routes
@app.route('/export/turmas/csv')
def export_turmas_csv():
    dados = data_manager.get_relatorio_turmas()
    csv_content = ReportExporter.export_turmas_csv(dados)
    
    response = make_response(csv_content)
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    response.headers['Content-Disposition'] = 'attachment; filename=relatorio_turmas.csv'
    return response

@app.route('/export/professores/csv')
def export_professores_csv():
    dados = data_manager.get_relatorio_professores()
    csv_content = ReportExporter.export_professores_csv(dados)
    
    response = make_response(csv_content)
    response.headers['Content-Type'] = 'text/csv; charset=utf-8'
    response.headers['Content-Disposition'] = 'attachment; filename=relatorio_professores.csv'
    return response

@app.route('/export/professor/<int:professor_id>/csv')
def export_professor_individual_csv(professor_id):
    try:
        dados = data_manager.get_relatorio_professor_individual(professor_id)
        csv_content = ReportExporter.export_professor_individual_csv(dados)
        
        response = make_response(csv_content)
        response.headers['Content-Type'] = 'text/csv; charset=utf-8'
        response.headers['Content-Disposition'] = f'attachment; filename=relatorio_{dados["professor_nome"].replace(" ", "_")}.csv'
        return response
    except Exception as e:
        flash(f'Erro ao exportar relatório: {str(e)}', 'error')
        return redirect(url_for('relatorios'))

@app.route('/relatorios/geral')
def relatorio_geral():
    dados_turmas = data_manager.get_relatorio_turmas()
    dados_professores = data_manager.get_relatorio_professores()
    summary = ReportExporter.get_general_summary(dados_turmas, dados_professores)
    
    return render_template('relatorio_geral.html', 
                         dados_turmas=dados_turmas, 
                         dados_professores=dados_professores, 
                         summary=summary)


