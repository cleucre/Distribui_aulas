import os
import logging
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from data_manager import DataManager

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
    return render_template('turmas.html', turmas=turmas)

@app.route('/turmas/add', methods=['POST'])
def add_turma():
    nome = request.form.get('nome')
    aulas_por_semana = request.form.get('aulas_por_semana')
    
    if not nome:
        flash('Nome da turma é obrigatório', 'error')
        return redirect(url_for('turmas'))
    
    if not aulas_por_semana or not aulas_por_semana.isdigit() or int(aulas_por_semana) <= 0:
        flash('Quantidade de aulas por semana deve ser um número positivo', 'error')
        return redirect(url_for('turmas'))
    
    try:
        data_manager.add_turma(nome, int(aulas_por_semana))
        flash('Turma adicionada com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao adicionar turma: {str(e)}', 'error')
    
    return redirect(url_for('turmas'))

@app.route('/turmas/edit/<int:turma_id>', methods=['POST'])
def edit_turma(turma_id):
    nome = request.form.get('nome')
    aulas_por_semana = request.form.get('aulas_por_semana')
    
    if not nome:
        flash('Nome da turma é obrigatório', 'error')
        return redirect(url_for('turmas'))
    
    if not aulas_por_semana or not aulas_por_semana.isdigit() or int(aulas_por_semana) <= 0:
        flash('Quantidade de aulas por semana deve ser um número positivo', 'error')
        return redirect(url_for('turmas'))
    
    try:
        data_manager.edit_turma(turma_id, nome, int(aulas_por_semana))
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
    
    if not all([turma_id, disciplina_id, professor_id]):
        flash('Todos os campos são obrigatórios', 'error')
        return redirect(url_for('alocacao'))
    
    try:
        data_manager.add_alocacao(int(turma_id), int(disciplina_id), int(professor_id))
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
