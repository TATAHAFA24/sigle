from .models import init_model, User, Base  # Assurez-vous que Base est bien importé
from .db_session import DBSessionManager
from sqlalchemy import create_engine

def setup_database(settings):
    engine_url = settings['sqlalchemy.url']
    print(f"Configuration de la base de données avec l'URL : {engine_url}")

    # Récupérer les paramètres du pool
    pool_size = int(settings.get('sqlalchemy.pool_size', 50))
    max_overflow = int(settings.get('sqlalchemy.max_overflow', 100))
    pool_timeout = int(settings.get('sqlalchemy.pool_timeout', 20))
    pool_recycle = int(settings.get('sqlalchemy.pool_recycle', 600))

    # Créer le moteur avec des paramètres de pool adaptés
    engine = create_engine(
        engine_url,
        pool_size=pool_size,
        max_overflow=max_overflow,
        pool_timeout=pool_timeout,
        pool_recycle=pool_recycle,
        pool_pre_ping=settings.get('sqlalchemy.pool_pre_ping', 'true').lower() == 'true'
    )

    # Initialiser le gestionnaire de sessions avec le moteur
    DBSessionManager.initialize(engine)

    # Lier les métadonnées aux tables
    Base.metadata.create_all(engine)

    print("Base de données initialisée avec succès.")

    try:
        session = DBSessionManager.get_session()
        print("DBSessionManager est correctement initialisé :", session)
    except Exception as e:
        print("Erreur :", str(e))


__all__ = ['DBSessionManager', 'User']

