from pyramid.view import view_config

@view_config(route_name='menu', renderer='templates/menu.jinja2')
def menu_view(request):
    tuser = request.session.get('tuser', None)
    log = request.session.get('log', None)
    return {
        'tuser': tuser,
        'log': log
    }
