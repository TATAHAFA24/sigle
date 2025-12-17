from sqlalchemy.orm import sessionmaker, scoped_session

class DBSessionManager:
    _session_factory = None

    @classmethod
    def initialize(cls, engine):
        # sessionmaker permet de créer des sessions
        cls._session_factory = scoped_session(sessionmaker(
            bind=engine,
            autocommit=False,  # Les sessions ne sont pas en mode autocommit
            autoflush=True,     # Les changements sont automatiquement "flushés" avant les requêtes
            expire_on_commit=False  # Les objets ne sont pas expirés après commit
        ))

    @classmethod
    def get_session(cls):
        if cls._session_factory is None:
            raise Exception("DBSessionManager not initialized.")
        # Retourne une nouvelle session basée sur le sessionmaker configuré
        return cls._session_factory()

    @classmethod
    def remove_session(cls):
        """ Utilisé pour supprimer la session actuelle du contexte en cas de besoin. """
        if cls._session_factory:
            cls._session_factory.remove()
