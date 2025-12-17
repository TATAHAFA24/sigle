import hashlib
from pyramid.view import view_config
from pyramid.httpexceptions import HTTPFound
from ..models.models import User, TypeUser, District
from ..models.db_session import DBSessionManager

@view_config(route_name='add_user', renderer='templates/utilisateur.jinja2')
def add_user(request):
    session = DBSessionManager.get_session()

    if request.method == 'POST':
        # Traitement des données du formulaire pour ajouter un utilisateur
        typeuser = request.POST.get('typeuser')
        district = request.POST.get('district')
        nom_userinfo = request.POST.get('nom_userinfo')
        prenom_userinfo = request.POST.get('prenom_userinfo')
        mdp_userinfo = request.POST.get('mdp_userinfo')  # Récupère en tant que chaîne de caractères
        login = request.POST.get('login')

        # Trouver le NUM_USERINFO le plus élevé existant et l'incrémenter de 1
        last_user = session.query(User).order_by(User.NUM_USERINFO.desc()).first()
        if last_user:
            new_num_userinfo = last_user.NUM_USERINFO + 1
        else:
            new_num_userinfo = 1

        # Crée un nouvel utilisateur
        new_user = User(
            NUM_USERINFO=new_num_userinfo,  # Assurez-vous de spécifier NUM_USERINFO si nécessaire
            code_typeuser=typeuser,
            code_district=district,
            NOM_USERINFO=nom_userinfo,
            prenom_userinfo=prenom_userinfo,
            mdp_userinfo=hash_password(mdp_userinfo),  # Hache le mot de passe
            LOGIN=login
        )

        session.add(new_user)
        session.commit()
        return HTTPFound(location=request.route_url('menu'))  # Redirection après l'ajout

    typeusers = session.query(TypeUser).all()
    districts = session.query(District).all()
    return {
        'typeusers': typeusers,
        'districts': districts
    }

def hash_password(password):
    # Assurez-vous que password est une chaîne de caractères
    if isinstance(password, bytes):
        password = password.decode('utf-8')
    return hashlib.md5(password.encode('utf-8')).hexdigest()
