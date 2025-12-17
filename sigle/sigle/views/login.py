import hashlib
from pyramid.view import view_config
from pyramid.httpexceptions import HTTPFound
from pyramid.security import remember, forget
from pyramid.response import Response
from sqlalchemy.exc import DBAPIError
from ..models.models import User
from ..models.db_session import DBSessionManager


@view_config(route_name='login', renderer='templates/login.jinja2', request_method='GET')
def login_view(request):
    return {}


@view_config(route_name='login', renderer='templates/login.jinja2', request_method='POST')
def login_submit(request):
    LOGIN = request.POST.get('LOGIN')
    mdp_userinfo = request.POST.get('mdp_userinfo').encode('utf-8')
    print(f"Valeur de name depuis le formulaire : {LOGIN}")
    print(f"Valeur de password depuis le formulaire : {mdp_userinfo}")

    try:
        session = DBSessionManager.get_session()
        print("Session obtenue dans login_submit :", session)
    except Exception as e:
        print("Erreur lors de l'obtention de la session :", str(e))
        return Response('Erreur de configuration: DBSessionManager non initialisé', status=500)

    try:
        # Recherche de l'utilisateur avec LOGIN
        user = session.query(User).filter_by(LOGIN=LOGIN).first()
        print("Utilisateur trouvé :", user)

        if user:
            # Hachage du mot de passe en MD5
            hashed_password = user.mdp_userinfo.encode('utf-8')
            md5_hash = hashlib.md5(mdp_userinfo).hexdigest()

            if md5_hash == hashed_password.decode('utf-8'):
                headers = remember(request, LOGIN)
                request.session['tuser'] = user.code_typeuser
                request.session['log'] = LOGIN
                request.session['nom'] = user.NOM_USERINFO
                request.session['prenom'] = user.prenom_userinfo
                return HTTPFound(location=request.route_url('menu'), headers=headers)  # Redirection vers '/menu'
            else:
                return HTTPFound(location=request.route_url('login'),
                                 headers={'error': 'Nom d\'utilisateur ou mot de passe invalide'})
        else:
            return HTTPFound(location=request.route_url('login'),
                             headers={'error': 'Nom d\'utilisateur ou mot de passe invalide'})

    except DBAPIError as e:
        session.rollback()
        print("Erreur de base de données :", str(e))
        return Response('Erreur de base de données', status=500)
    finally:
        session.close()


@view_config(route_name='logout')
def logout_view(request):
    headers = forget(request)
    # Supprime les informations de session lors de la déconnexion
    request.session.pop('tuser', None)
    request.session.pop('log', None)
    request.session.pop('prenom', None)
    request.session.pop('nom', None)
    return HTTPFound(location=request.route_url('login'), headers=headers)
