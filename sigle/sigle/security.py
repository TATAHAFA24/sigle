from pyramid.security import Allowed


class MySecurityPolicy:
    def authenticated_userid(self, request):
        # Extrait l'ID de l'utilisateur authentifié depuis le cookie
        return request.authenticated_userid

    def remember(self, request, userid, **kw):
        # Ajoutez une simple logique de mémoire ici
        return []

    def forget(self, request, **kw):
        # Ajoutez une simple logique d'oubli ici
        return []

    def permits(self, request, context, permission):
        return Allowed('Always allow')  # Simplification pour cet exemple

    def identity(self, request):
        return request.authenticated_userid
