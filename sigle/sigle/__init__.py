from pyramid.config import Configurator
from pyramid.session import SignedCookieSessionFactory
from .views.login import login_view, login_submit
from .views.menu import menu_view
from .views.add_user import add_user
from .security import MySecurityPolicy
from .models import setup_database  # Import dynamique pour éviter les problèmes de dépendance circulaire

def main(global_config, **settings):
    """ This function returns a Pyramid WSGI application. """
    session_factory = SignedCookieSessionFactory('itsaseekreet')

    with Configurator(settings=settings) as config:
        setup_database(settings)  # Initialise la base de données
        print("setup_database appelé avec succès.")
        config.set_session_factory(session_factory)  # Configuration de la factory de session

        config.set_security_policy(MySecurityPolicy())

        config.include('pyramid_jinja2')
        config.include('.routes')
        config.scan()

    return config.make_wsgi_app()
