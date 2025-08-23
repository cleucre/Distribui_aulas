import os
import logging
import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, make_response, session, g
from functools import wraps
from data_manager_mongo import DataManager
from utils import ReportExporter, TurnoManager, ValidationUtils
from document_exporter import DocumentExporter
from auth_manager_mongo import AuthManager
from mongo_config import init_mongo

# Configure logging
logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev_secret_key_for_local_development")

# Inicializa a conexão com MongoDB
init_mongo()

# Filtro para formatar datas
@app.template_filter('datetime')
def format_datetime(value, format='%d/%m/%Y %H:%M'):
    if value is None:
        return ""
    if isinstance(value, str):
        from datetime import datetime
        try:
            value = datetime.fromisoformat(value)
        except ValueError:
            return value
    return value.strftime(format)

# Initialize managers
auth_manager = AuthManager()
data_manager = None  # Will be initialized per user session

# Middleware para verificar autenticação
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Por favor, faça login para acessar esta página', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Middleware para inicializar o data_manager para a escola do usuário logado
@app.before_request
def load_user_data():
    if 'user_id' in session:
        user_id = session['user_id']
        # Verifica se é um superadmin
        if 'is_superadmin' in session and session['is_superadmin']:
            # Busca o superadmin na coleção de usuários
            usuarios_collection = auth_manager.escolas_collection.database.usuarios
            user = usuarios_collection.find_one({'id': user_id})
            if user:
                g.user = {'id': user['id'], 'nome': user['nome'], 'email': user['email'], 'perfil': 'superadmin'}
                # Não inicializa data_manager para superadmin
            else:
                # Se o usuário não existir mais, limpa a sessão
                session.clear()
        else:
            # Busca escola normal
            user = auth_manager.get_escola_by_id(user_id)  # Usando escola_id como user_id para simplificar
            if user:
                g.user = {'id': user['id'], 'nome': user['nome'], 'email': user['email'], 'perfil': 'admin'}
                g.escola = user
                # Inicializa o data_manager com o ID da escola
                global data_manager
                data_manager = DataManager(escola_id=user['id'])
            else:
                # Se o usuário não existir mais, limpa a sessão
                session.clear()

# Rotas de autenticação
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        # Se for superadmin, redireciona para o painel de superadmin
        if 'is_superadmin' in session and session['is_superadmin']:
            return redirect(url_for('admin_escola'))  # Por enquanto, redireciona para o mesmo painel
        # Senão, redireciona para o painel da escola
        return redirect(url_for('admin_escola'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        senha = request.form.get('senha')
        
        if not email or not senha:
            flash('Por favor, preencha todos os campos', 'danger')
            return render_template('login.html')
        
        # Primeiro verifica se é um superadmin
        usuarios_collection = auth_manager.escolas_collection.database.usuarios
        superadmin = usuarios_collection.find_one({'email': email, 'perfil': 'superadmin'})
        
        if superadmin and superadmin.get('senha_hash') == auth_manager._hash_password(senha):
            # Login como superadmin
            session['user_id'] = superadmin['id']
            session['is_superadmin'] = True
            flash(f'Bem-vindo, {superadmin["nome"]}!', 'success')
            return redirect(url_for('admin_escola'))  # Por enquanto, redireciona para o mesmo painel
        
        # Se não for superadmin, tenta autenticar como escola normal
        token = auth_manager.authenticate(email, senha)
        if token:
            escola_id = auth_manager.validate_token(token)
            if escola_id:
                session['user_id'] = escola_id
                session['is_superadmin'] = False
                escola = auth_manager.get_escola_by_id(escola_id)
                flash(f'Bem-vindo, {escola["nome"]}!', 'success')
                return redirect(url_for('admin_escola'))
        
        flash('Email ou senha incorretos', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    # Limpa todas as variáveis de sessão, incluindo is_superadmin
    session.clear()
    flash('Você saiu do sistema', 'info')
    return redirect(url_for('login'))

@app.route('/cadastro-escola', methods=['GET', 'POST'])
def cadastro_escola():
    if request.method == 'POST':
        # Dados da escola
        nome = request.form.get('nome')
        endereco = request.form.get('endereco')
        telefone = request.form.get('telefone')
        email = request.form.get('email')
        
        # Dados do administrador
        admin_nome = request.form.get('admin_nome')
        admin_email = request.form.get('admin_email')
        senha = request.form.get('admin_senha')
        senha_conf = request.form.get('admin_senha_conf')
        
        # Validações básicas
        if not all([nome, endereco, telefone, email, admin_nome, admin_email, senha]):
            flash('Por favor, preencha todos os campos obrigatórios', 'danger')
            return render_template('cadastro_escola.html')
            
        if senha != senha_conf:
            flash('As senhas não coincidem', 'danger')
            return render_template('cadastro_escola.html')
            
        if len(senha) < 8:
            flash('A senha deve ter pelo menos 8 caracteres', 'danger')
            return render_template('cadastro_escola.html')
        
        # Verifica se já existe uma escola com este email
        if auth_manager.get_escola_by_email(email):
            flash('Já existe uma escola cadastrada com este email', 'danger')
            return render_template('cadastro_escola.html')
        
        try:
            # Cadastra a escola
            escola_id = auth_manager.add_escola(nome, email, senha, endereco=endereco, telefone=telefone, admin_nome=admin_nome, admin_email=admin_email)
            
            # Inicializa o data_manager para a nova escola
            DataManager(escola_id=escola_id)
            
            flash('Escola cadastrada com sucesso! Agora você pode fazer login.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            flash(f'Erro ao cadastrar escola: {str(e)}', 'danger')
    
    return render_template('cadastro_escola.html')

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('admin_escola'))
    return redirect(url_for('login'))

# Rota para o painel do superadmin
@app.route('/superadmin')
@login_required
def superadmin_dashboard():
    # Verifica se é superadmin
    if not ('is_superadmin' in session and session['is_superadmin']):
        flash('Acesso negado. Você não tem permissão para acessar esta área.', 'danger')
        return redirect(url_for('admin_escola'))
    
    # Lista todas as escolas
    escolas = auth_manager.get_escolas()
    
    return render_template('superadmin_dashboard.html', escolas=escolas)

# Rota para o painel administrativo da escola
@app.route('/admin')
@login_required
def admin_escola():
    # Verifica se é superadmin
    if 'is_superadmin' in session and session['is_superadmin']:
        # Para superadmin, mostra um painel simplificado
        return render_template('admin_escola.html', 
                           current_user=g.user,
                           is_superadmin=True)
    
    # Para escolas normais
    escola = g.escola
    
    # Estatísticas para o dashboard
    stats = {
        'professores': len(data_manager.get_professores()),
        'disciplinas': len(data_manager.get_disciplinas()),
        'turmas': len(data_manager.get_turmas()),
        'aulas_alocadas': data_manager.get_total_aulas_alocadas(),
        'prof_completos': data_manager.get_professores_com_alocacao_completa(),
        'prof_parciais': data_manager.get_professores_com_alocacao_parcial(),
        'prof_sem_alocacao': data_manager.get_professores_sem_alocacao()
    }
    
    return render_template('admin_escola.html', 
                           escola=escola, 
                           stats=stats,
                           current_user=g.user)

@app.route('/escola/editar/<int:escola_id>', methods=['GET', 'POST'])
@login_required
def editar_escola(escola_id):
    # Verifica se a escola é a mesma do usuário logado
    if g.escola['id'] != escola_id:
        flash('Acesso negado', 'danger')
        return redirect(url_for('admin_escola'))
    
    escola = g.escola
    
    if request.method == 'POST':
        nome = request.form.get('nome')
        email = request.form.get('email')
        
        if not all([nome, email]):
            flash('Por favor, preencha todos os campos obrigatórios', 'danger')
            return render_template('editar_escola.html', escola=escola)
        
        # Verifica se o email já está em uso por outra escola
        escola_existente = auth_manager.get_escola_by_email(email)
        if escola_existente and escola_existente['id'] != escola_id:
            flash('Este email já está sendo usado por outra instituição', 'danger')
            return render_template('editar_escola.html', escola=escola)
        
        try:
            # Atualiza a escola no MongoDB
            auth_manager.escolas_collection.update_one(
                {'id': escola_id},
                {'$set': {'nome': nome, 'email': email}}
            )
            flash('Informações da escola atualizadas com sucesso!', 'success')
            return redirect(url_for('admin_escola'))
        except Exception as e:
            flash(f'Erro ao atualizar informações: {str(e)}', 'danger')
    
    return render_template('editar_escola.html', escola=escola)

# Rotas para Professores
@app.route('/professores')
@login_required
def professores():
    professores = data_manager.get_professores()
    disciplinas = data_manager.get_disciplinas()
    return render_template('professores.html', professores=professores, disciplinas=disciplinas)

@app.route('/professores/add', methods=['POST'])
def add_professor():
    try:
        nome = request.form.get('nome')
        disciplinas = request.form.getlist('disciplinas')
        
        if not nome or not disciplinas:
            flash('Por favor, preencha todos os campos', 'danger')
            return redirect(url_for('professores'))
        
        data_manager.add_professor(nome, disciplinas)
        flash('Professor adicionado com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao adicionar professor: {str(e)}', 'danger')
    
    return redirect(url_for('professores'))

@app.route('/professores/edit/<int:professor_id>', methods=['POST'])
def edit_professor(professor_id):
    try:
        nome = request.form.get('nome')
        disciplinas = request.form.getlist('disciplinas')
        
        if not nome or not disciplinas:
            flash('Por favor, preencha todos os campos', 'danger')
            return redirect(url_for('professores'))
        
        data_manager.edit_professor(professor_id, nome, disciplinas)
        flash('Professor atualizado com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao atualizar professor: {str(e)}', 'danger')
    
    return redirect(url_for('professores'))

@app.route('/professores/delete/<int:professor_id>')
def delete_professor(professor_id):
    try:
        data_manager.delete_professor(professor_id)
        flash('Professor removido com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao remover professor: {str(e)}', 'danger')
    
    return redirect(url_for('professores'))

# Rotas para Disciplinas
@app.route('/disciplinas')
@login_required
def disciplinas():
    disciplinas = data_manager.get_disciplinas()
    return render_template('disciplinas.html', disciplinas=disciplinas)

@app.route('/disciplinas/add', methods=['POST'])
def add_disciplina():
    try:
        nome = request.form.get('nome')
        
        if not nome:
            flash('Por favor, informe o nome da disciplina', 'danger')
            return redirect(url_for('disciplinas'))
        
        data_manager.add_disciplina(nome)
        flash('Disciplina adicionada com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao adicionar disciplina: {str(e)}', 'danger')
    
    return redirect(url_for('disciplinas'))

@app.route('/disciplinas/edit/<int:disciplina_id>', methods=['POST'])
def edit_disciplina(disciplina_id):
    try:
        nome = request.form.get('nome')
        
        if not nome:
            flash('Por favor, informe o nome da disciplina', 'danger')
            return redirect(url_for('disciplinas'))
        
        data_manager.edit_disciplina(disciplina_id, nome)
        flash('Disciplina atualizada com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao atualizar disciplina: {str(e)}', 'danger')
    
    return redirect(url_for('disciplinas'))

@app.route('/disciplinas/delete/<int:disciplina_id>')
def delete_disciplina(disciplina_id):
    try:
        data_manager.delete_disciplina(disciplina_id)
        flash('Disciplina removida com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao remover disciplina: {str(e)}', 'danger')
    
    return redirect(url_for('disciplinas'))

# Rotas para Turmas
@app.route('/turmas')
@login_required
def turmas():
    turmas = data_manager.get_turmas()
    disciplinas = data_manager.get_disciplinas()
    return render_template('turmas.html', turmas=turmas, disciplinas=disciplinas, turnos=TurnoManager.get_turnos())

@app.route('/turmas/add', methods=['POST'])
def add_turma():
    try:
        nome = request.form.get('nome')
        aulas_por_semana = request.form.get('aulas_por_semana')
        turno = request.form.get('turno')
        
        if not nome or not aulas_por_semana or not turno:
            flash('Por favor, preencha todos os campos', 'danger')
            return redirect(url_for('turmas'))
        
        try:
            aulas_por_semana = int(aulas_por_semana)
            if aulas_por_semana <= 0 or aulas_por_semana > 50:
                raise ValueError("Número de aulas inválido")
        except ValueError:
            flash('O número de aulas por semana deve ser um número inteiro positivo', 'danger')
            return redirect(url_for('turmas'))
        
        data_manager.add_turma(nome, aulas_por_semana, turno)
        flash('Turma adicionada com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao adicionar turma: {str(e)}', 'danger')
    
    return redirect(url_for('turmas'))

@app.route('/turmas/edit/<int:turma_id>', methods=['POST'])
def edit_turma(turma_id):
    try:
        nome = request.form.get('nome')
        aulas_por_semana = request.form.get('aulas_por_semana')
        turno = request.form.get('turno')
        
        if not nome or not aulas_por_semana or not turno:
            flash('Por favor, preencha todos os campos', 'danger')
            return redirect(url_for('turmas'))
        
        try:
            aulas_por_semana = int(aulas_por_semana)
            if aulas_por_semana <= 0 or aulas_por_semana > 50:
                raise ValueError("Número de aulas inválido")
        except ValueError:
            flash('O número de aulas por semana deve ser um número inteiro positivo', 'danger')
            return redirect(url_for('turmas'))
        
        data_manager.edit_turma(turma_id, nome, aulas_por_semana, turno)
        flash('Turma atualizada com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao atualizar turma: {str(e)}', 'danger')
    
    return redirect(url_for('turmas'))

@app.route('/turmas/delete/<int:turma_id>')
def delete_turma(turma_id):
    try:
        data_manager.delete_turma(turma_id)
        flash('Turma removida com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao remover turma: {str(e)}', 'danger')
    
    return redirect(url_for('turmas'))

@app.route('/turmas/disciplinas_bloqueadas/<int:turma_id>', methods=['GET'])
@login_required
def disciplinas_bloqueadas(turma_id):
    turma = data_manager.get_turma_by_id(turma_id)
    if not turma:
        flash('Turma não encontrada', 'danger')
        return redirect(url_for('turmas'))
    
    disciplinas = data_manager.get_disciplinas()
    disciplinas_bloqueadas = data_manager.get_disciplinas_bloqueadas(turma_id)
    
    return render_template('disciplinas_bloqueadas.html', 
                           turma=turma, 
                           disciplinas=disciplinas, 
                           disciplinas_bloqueadas=disciplinas_bloqueadas)

@app.route('/turmas/disciplinas_bloqueadas_multiplas', methods=['GET'])
@login_required
def disciplinas_bloqueadas_multiplas():
    turmas = data_manager.get_turmas()
    disciplinas = data_manager.get_disciplinas()
    
    return render_template('disciplinas_bloqueadas_multiplas.html', 
                           turmas=turmas, 
                           disciplinas=disciplinas)

@app.route('/turmas/bloquear_disciplina', methods=['POST'])
@login_required
def bloquear_disciplina():
    try:
        turma_id = int(request.form.get('turma_id'))
        disciplina_id = int(request.form.get('disciplina_id'))
        
        data_manager.bloquear_disciplina(turma_id, disciplina_id)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/turmas/bloquear_disciplina_multiplas', methods=['POST'])
@login_required
def bloquear_disciplina_multiplas():
    try:
        turma_id = int(request.form.get('turma_id'))
        disciplina_id = int(request.form.get('disciplina_id'))
        
        # Verifica se a disciplina já está alocada para a turma
        alocacao_query = {
            'turma_id': turma_id,
            'disciplina_id': disciplina_id
        }
        if data_manager.escola_id is not None:
            alocacao_query['escola_id'] = data_manager.escola_id
            
        if data_manager.alocacoes_collection.count_documents(alocacao_query) > 0:
            return jsonify({'success': False, 'error': 'Não é possível bloquear uma disciplina que já está alocada para a turma'})
        
        data_manager.bloquear_disciplina(turma_id, disciplina_id)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/turmas/desbloquear_disciplina', methods=['POST'])
@login_required
def desbloquear_disciplina():
    try:
        turma_id = int(request.form.get('turma_id'))
        disciplina_id = int(request.form.get('disciplina_id'))
        
        data_manager.desbloquear_disciplina(turma_id, disciplina_id)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/turmas/desbloquear_disciplina_multiplas', methods=['POST'])
@login_required
def desbloquear_disciplina_multiplas():
    try:
        turma_id = int(request.form.get('turma_id'))
        disciplina_id = int(request.form.get('disciplina_id'))
        
        data_manager.desbloquear_disciplina(turma_id, disciplina_id)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

# Rotas para Alocação
@app.route('/alocacao')
@login_required
def alocacao():
    turmas = data_manager.get_turmas()
    disciplinas = data_manager.get_disciplinas()
    professores = data_manager.get_professores()
    alocacoes = data_manager.get_alocacoes()
    
    # Adiciona o nome do professor em cada alocação para facilitar a exibição
    for alocacao in alocacoes:
        professor = next((p for p in professores if p['id'] == alocacao['professor_id']), None)
        if professor:
            alocacao['professor_nome'] = professor['nome']
    
    # Obtém as disciplinas bloqueadas para cada turma
    disciplinas_bloqueadas_por_turma = {}
    for turma in turmas:
        disciplinas_bloqueadas_por_turma[turma['id']] = data_manager.get_disciplinas_bloqueadas(turma['id'])
    
    return render_template('alocacao.html', 
                           turmas=turmas, 
                           disciplinas=disciplinas, 
                           professores=professores,
                           alocacoes=alocacoes,
                           disciplinas_bloqueadas_por_turma=disciplinas_bloqueadas_por_turma)

@app.route('/alocacao/professores/<int:disciplina_id>')
def get_professores_por_disciplina(disciplina_id):
    try:
        professores = data_manager.get_professores_por_disciplina(disciplina_id)
        return jsonify(professores)
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/alocacao/add', methods=['POST'])
def add_alocacao():
    try:
        turma_id = request.form.get('turma_id')
        disciplina_id = request.form.get('disciplina_id')
        professor_id = request.form.get('professor_id')
        quantidade_aulas = request.form.get('quantidade_aulas', '1')
        
        if not turma_id or not disciplina_id or not professor_id:
            flash('Por favor, preencha todos os campos', 'danger')
            return redirect(url_for('alocacao'))
        
        try:
            turma_id = int(turma_id)
            disciplina_id = int(disciplina_id)
            professor_id = int(professor_id)
            quantidade_aulas = int(quantidade_aulas)
        except ValueError:
            flash('Valores inválidos', 'danger')
            return redirect(url_for('alocacao'))
        
        data_manager.add_alocacao(turma_id, disciplina_id, professor_id, quantidade_aulas)
        flash('Alocação adicionada com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao adicionar alocação: {str(e)}', 'danger')
    
    return redirect(url_for('alocacao'))

@app.route('/alocacao/delete/<int:turma_id>/<int:disciplina_id>')
def delete_alocacao(turma_id, disciplina_id):
    try:
        data_manager.delete_alocacao(turma_id, disciplina_id)
        flash('Alocação removida com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao remover alocação: {str(e)}', 'danger')
    
    return redirect(url_for('alocacao'))

@app.route('/alocacao/delete', methods=['POST'])
def delete_alocacao_post():
    turma_id = request.form.get('turma_id')
    disciplina_id = request.form.get('disciplina_id')
    
    if not all([turma_id, disciplina_id]):
        flash('Parâmetros inválidos', 'danger')
        return redirect(url_for('alocacao'))
    
    try:
        data_manager.delete_alocacao(int(turma_id), int(disciplina_id))
        flash('Alocação removida com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao remover alocação: {str(e)}', 'danger')
    
    return redirect(url_for('alocacao'))

# Rotas para Usuários
@app.route('/usuarios/adicionar', methods=['GET', 'POST'])
@login_required
def adicionar_usuario():
    # Verifica se o usuário tem permissão (apenas administradores)
    if g.user['perfil'] != 'admin':
        flash('Você não tem permissão para adicionar usuários', 'danger')
        return redirect(url_for('admin_escola'))
    
    if request.method == 'POST':
        nome = request.form.get('nome')
        email = request.form.get('email')
        perfil = request.form.get('perfil')
        senha = request.form.get('senha')
        senha_conf = request.form.get('senha_conf')
        
        if not all([nome, email, perfil, senha]):
            flash('Por favor, preencha todos os campos obrigatórios', 'danger')
            return render_template('usuario_form.html')
            
        if senha != senha_conf:
            flash('As senhas não coincidem', 'danger')
            return render_template('usuario_form.html')
            
        if len(senha) < 8:
            flash('A senha deve ter pelo menos 8 caracteres', 'danger')
            return render_template('usuario_form.html')
        
        # Verifica se já existe um usuário com este email
        usuarios_collection = auth_manager.escolas_collection.database.usuarios
        usuario_existente = usuarios_collection.find_one({'email': email})
        if usuario_existente:
            flash('Já existe um usuário cadastrado com este email', 'danger')
            return render_template('usuario_form.html')
        
        try:
            # Gera um ID único para o usuário
            ultimo_usuario = usuarios_collection.find_one(sort=[('id', -1)])
            novo_id = 1
            if ultimo_usuario:
                novo_id = ultimo_usuario['id'] + 1
                
            # Cria o novo usuário
            novo_usuario = {
                'id': novo_id,
                'nome': nome.strip(),
                'email': email.strip().lower(),
                'senha_hash': auth_manager._hash_password(senha),
                'escola_id': g.escola['id'],
                'perfil': perfil,
                'ativo': True,
                'data_cadastro': datetime.datetime.now()
            }
            
            # Insere o usuário no banco
            usuarios_collection.insert_one(novo_usuario)
            
            flash('Usuário adicionado com sucesso!', 'success')
            return redirect(url_for('admin_escola'))
        except Exception as e:
            flash(f'Erro ao adicionar usuário: {str(e)}', 'danger')
    
    return render_template('usuario_form.html')

@app.route('/usuarios/editar/<int:usuario_id>', methods=['GET', 'POST'])
@login_required
def editar_usuario(usuario_id):
    # Verifica se o usuário tem permissão (apenas administradores)
    if g.user['perfil'] != 'admin':
        flash('Você não tem permissão para editar usuários', 'danger')
        return redirect(url_for('admin_escola'))
    
    # Busca o usuário no banco
    usuarios_collection = auth_manager.escolas_collection.database.usuarios
    usuario = usuarios_collection.find_one({'id': usuario_id, 'escola_id': g.escola['id']})
    
    if not usuario:
        flash('Usuário não encontrado', 'danger')
        return redirect(url_for('admin_escola'))
    
    if request.method == 'POST':
        nome = request.form.get('nome')
        email = request.form.get('email')
        perfil = request.form.get('perfil')
        senha = request.form.get('senha')
        senha_conf = request.form.get('senha_conf')
        
        if not all([nome, email, perfil]):
            flash('Por favor, preencha todos os campos obrigatórios', 'danger')
            return render_template('usuario_form.html', usuario=usuario)
        
        # Verifica se o email já está em uso por outro usuário
        usuario_existente = usuarios_collection.find_one({'email': email, 'id': {'$ne': usuario_id}})
        if usuario_existente:
            flash('Este email já está sendo usado por outro usuário', 'danger')
            return render_template('usuario_form.html', usuario=usuario)
        
        # Prepara os dados para atualização
        update_data = {
            'nome': nome.strip(),
            'email': email.strip().lower(),
            'perfil': perfil
        }
        
        # Se a senha foi fornecida, atualiza também
        if senha:
            if senha != senha_conf:
                flash('As senhas não coincidem', 'danger')
                return render_template('usuario_form.html', usuario=usuario)
                
            if len(senha) < 8:
                flash('A senha deve ter pelo menos 8 caracteres', 'danger')
                return render_template('usuario_form.html', usuario=usuario)
                
            update_data['senha_hash'] = auth_manager._hash_password(senha)
        
        try:
            # Atualiza o usuário no banco
            usuarios_collection.update_one(
                {'id': usuario_id},
                {'$set': update_data}
            )
            
            flash('Usuário atualizado com sucesso!', 'success')
            return redirect(url_for('admin_escola'))
        except Exception as e:
            flash(f'Erro ao atualizar usuário: {str(e)}', 'danger')
    
    return render_template('usuario_form.html', usuario=usuario)

@app.route('/usuarios/alternar-status/<int:usuario_id>')
@login_required
def alternar_status_usuario(usuario_id):
    # Verifica se o usuário tem permissão (apenas administradores)
    if g.user['perfil'] != 'admin':
        flash('Você não tem permissão para alterar status de usuários', 'danger')
        return redirect(url_for('admin_escola'))
    
    # Busca o usuário no banco
    usuarios_collection = auth_manager.escolas_collection.database.usuarios
    usuario = usuarios_collection.find_one({'id': usuario_id, 'escola_id': g.escola['id']})
    
    if not usuario:
        flash('Usuário não encontrado', 'danger')
        return redirect(url_for('admin_escola'))
    
    # Não permite desativar o próprio usuário
    if usuario['id'] == g.user['id']:
        flash('Você não pode desativar seu próprio usuário', 'danger')
        return redirect(url_for('admin_escola'))
    
    try:
        # Alterna o status do usuário
        novo_status = not usuario.get('ativo', True)
        usuarios_collection.update_one(
            {'id': usuario_id},
            {'$set': {'ativo': novo_status}}
        )
        
        status_msg = 'ativado' if novo_status else 'desativado'
        flash(f'Usuário {status_msg} com sucesso!', 'success')
    except Exception as e:
        flash(f'Erro ao alterar status do usuário: {str(e)}', 'danger')
    
    return redirect(url_for('admin_escola'))

# Rotas para Relatórios
@app.route('/relatorios')
@login_required
def relatorios():
    return render_template('relatorios.html')

@app.route('/relatorios/turmas')
@login_required
def relatorio_turmas():
    global data_manager
    # Verifica se data_manager está inicializado
    if data_manager is None:
        # Se não estiver inicializado, cria uma instância temporária
        temp_data_manager = DataManager()
        relatorio = temp_data_manager.get_relatorio_turmas()
    else:
        relatorio = data_manager.get_relatorio_turmas()
    return render_template('relatorio_turmas.html', dados=relatorio)

@app.route('/relatorios/professores')
@login_required
def relatorio_professores():
    global data_manager
    # Verifica se data_manager está inicializado
    if data_manager is None:
        # Se não estiver inicializado, cria uma instância temporária
        temp_data_manager = DataManager()
        relatorio = temp_data_manager.get_relatorio_professores()
    else:
        relatorio = data_manager.get_relatorio_professores()
    return render_template('relatorio_professores.html', relatorio=relatorio)

@app.route('/relatorios/professor/<int:professor_id>')
@login_required
def relatorio_professor_individual(professor_id):
    try:
        relatorio = data_manager.get_relatorio_professor_individual(professor_id)
        return render_template('relatorio_professor_individual.html', relatorio=relatorio)
    except Exception as e:
        flash(f'Erro ao gerar relatório: {str(e)}', 'danger')
        return redirect(url_for('relatorio_professores'))

@app.route('/teste-acesso/<int:professor_id>')
def teste_acesso(professor_id):
    try:
        # Inicializa um data_manager local para teste
        local_data_manager = DataManager()
        relatorio = local_data_manager.get_relatorio_professor_individual(professor_id)
        # Converter para objeto simples para debug
        relatorio_str = str(relatorio)
        return f"<pre>Tipo: {type(relatorio)}\nConteúdo: {relatorio_str}</pre>"
    except Exception as e:
        return f'Erro: {str(e)}'

@app.route('/teste-relatorio/<int:professor_id>')
def teste_relatorio(professor_id):
    try:
        # Inicializa um data_manager local para teste
        local_data_manager = DataManager()
        relatorio = local_data_manager.get_relatorio_professor_individual(professor_id)
        # Renderiza o template simplificado com os dados
        return render_template('teste_relatorio.html', relatorio=relatorio)
    except Exception as e:
        return f'Erro: {str(e)}'

@app.route('/relatorios/geral')
@login_required
def relatorio_geral():
    try:
        dados_turmas = data_manager.get_relatorio_turmas()
        dados_professores = data_manager.get_relatorio_professores()
        
        # Importar ReportExporter para gerar o resumo geral
        from utils import ReportExporter
        summary = ReportExporter.get_general_summary(dados_turmas, dados_professores)
        
        return render_template('relatorio_geral.html', 
                             dados_turmas=dados_turmas, 
                             dados_professores=dados_professores, 
                             summary=summary)
    except Exception as e:
        flash(f'Erro ao gerar relatório geral: {str(e)}', 'danger')
        return redirect(url_for('relatorios'))

# Rotas para Exportação
@app.route('/exportar/relatorio-turmas')
@login_required
def exportar_relatorio_turmas():
    try:
        relatorio = data_manager.get_relatorio_turmas()
        exporter = ReportExporter()
        pdf_data = exporter.export_turmas_report(relatorio, g.escola['nome'])
        
        response = make_response(pdf_data)
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = 'attachment; filename=relatorio_turmas.pdf'
        return response
    except Exception as e:
        flash(f'Erro ao exportar relatório: {str(e)}', 'danger')
        return redirect(url_for('relatorio_turmas'))

@app.route('/exportar/relatorio-professores')
@login_required
def exportar_relatorio_professores():
    try:
        relatorio = data_manager.get_relatorio_professores()
        exporter = ReportExporter()
        pdf_data = exporter.export_professores_report(relatorio, g.escola['nome'])
        
        response = make_response(pdf_data)
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = 'attachment; filename=relatorio_professores.pdf'
        return response
    except Exception as e:
        flash(f'Erro ao exportar relatório: {str(e)}', 'danger')
        return redirect(url_for('relatorio_professores'))

@app.route('/exportar/relatorio-professores-docx')
@login_required
def exportar_relatorio_professores_docx():
    try:
        relatorio = data_manager.get_relatorio_professores()
        exporter = DocumentExporter()
        docx_data = exporter.export_all_professors_docx(relatorio, g.escola['nome'])
        
        response = make_response(docx_data)
        response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        response.headers['Content-Disposition'] = 'attachment; filename=relatorio_professores.docx'
        return response
    except Exception as e:
        flash(f'Erro ao exportar relatório DOCX: {str(e)}', 'danger')
        return redirect(url_for('relatorio_professores'))

@app.route('/exportar/relatorio-professor/<int:professor_id>')
@login_required
def exportar_relatorio_professor_individual(professor_id):
    try:
        relatorio = data_manager.get_relatorio_professor_individual(professor_id)
        exporter = ReportExporter()
        pdf_data = exporter.export_professor_individual_report(relatorio, g.escola['nome'])
        
        response = make_response(pdf_data)
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename=relatorio_professor_{professor_id}.pdf'
        return response
    except Exception as e:
        flash(f'Erro ao exportar relatório: {str(e)}', 'danger')
        return redirect(url_for('relatorio_professores'))

@app.route('/exportar/relatorio-professor/<int:professor_id>/docx')
@login_required
def exportar_relatorio_professor_individual_docx(professor_id):
    try:
        relatorio = data_manager.get_relatorio_professor_individual(professor_id)
        exporter = ReportExporter()
        docx_data = exporter.export_professor_individual_docx(relatorio, g.escola['nome'])
        
        response = make_response(docx_data)
        response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        response.headers['Content-Disposition'] = f'attachment; filename=relatorio_professor_{professor_id}.docx'
        return response
    except Exception as e:
        flash(f'Erro ao exportar relatório DOCX: {str(e)}', 'danger')
        return redirect(url_for('relatorio_professores'))

@app.route('/exportar/documento-alocacao')
@login_required
def exportar_documento_alocacao():
    try:
        relatorio_turmas = data_manager.get_relatorio_turmas()
        relatorio_professores = data_manager.get_relatorio_professores()
        
        exporter = DocumentExporter()
        docx_data = exporter.export_alocacao_document(
            relatorio_turmas, 
            relatorio_professores, 
            g.escola['nome']
        )
        
        response = make_response(docx_data)
        response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        response.headers['Content-Disposition'] = 'attachment; filename=documento_alocacao.docx'
        return response
    except Exception as e:
        flash(f'Erro ao exportar documento: {str(e)}', 'danger')
        return redirect(url_for('admin_escola'))

# Rotas para exportação CSV
@app.route('/export/turmas/csv')
@login_required
def export_turmas_csv():
    try:
        from utils import ReportExporter
        dados = data_manager.get_relatorio_turmas()
        csv_content = ReportExporter.export_turmas_csv(dados)
        
        response = make_response(csv_content)
        response.headers['Content-Type'] = 'text/csv; charset=utf-8'
        response.headers['Content-Disposition'] = 'attachment; filename=relatorio_turmas.csv'
        return response
    except Exception as e:
        flash(f'Erro ao exportar CSV: {str(e)}', 'danger')
        return redirect(url_for('relatorio_turmas'))

@app.route('/export/professores/csv')
@login_required
def export_professores_csv():
    try:
        from utils import ReportExporter
        dados = data_manager.get_relatorio_professores()
        csv_content = ReportExporter.export_professores_csv(dados)
        
        response = make_response(csv_content)
        response.headers['Content-Type'] = 'text/csv; charset=utf-8'
        response.headers['Content-Disposition'] = 'attachment; filename=relatorio_professores.csv'
        return response
    except Exception as e:
        flash(f'Erro ao exportar CSV: {str(e)}', 'danger')
        return redirect(url_for('relatorio_professores'))

@app.route('/export/professor/<int:professor_id>/csv')
@login_required
def export_professor_individual_csv(professor_id):
    try:
        from utils import ReportExporter
        relatorio = data_manager.get_relatorio_professor_individual(professor_id)
        csv_content = ReportExporter.export_professor_individual_csv(relatorio)
        
        response = make_response(csv_content)
        response.headers['Content-Type'] = 'text/csv; charset=utf-8'
        response.headers['Content-Disposition'] = f'attachment; filename=relatorio_{relatorio["professor_nome"].replace(" ", "_")}.csv'
        return response
    except Exception as e:
        flash(f'Erro ao exportar CSV: {str(e)}', 'danger')
        return redirect(url_for('relatorio_professores'))

if __name__ == '__main__':
    app.run(debug=True)