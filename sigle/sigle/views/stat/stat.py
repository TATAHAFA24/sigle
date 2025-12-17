from pyramid.view import view_config
from pyramid.response import Response
from sqlalchemy import func, and_, extract, case
from datetime import datetime
from sigle.models.models import Electeur
from sigle.models import DBSessionManager


@view_config(route_name='stat', renderer='sigle:templates/stat.jinja2')
def stat(request):
    """
    Vue pour les statistiques
    """
    return {
        'status': 'success',
        'message': 'Statistiques'
    }


@view_config(route_name='api_stat', renderer='json', request_method='POST')
def api_stat(request):
    """
    API pour récupérer les statistiques par district
    """
    try:
        district = request.POST.get('district', '')
        
        if not district:
            return {'success': False, 'error': 'District requis'}
        
        session = DBSessionManager.get_session()
        
        # Requête simplifiée avec des joints explicites
        from sigle.models.models import Bv, CV, Fokontany, Commune, District as DistrictModel
        
        query = session.query(
            func.count(Electeur.IDFELECT).label('total'),
            func.sum(
                case(
                    (Electeur.SEXE == 'Feminin', 1),
                    else_=0
                )
            ).label('feminin'),
            func.sum(
                case(
                    (Electeur.SEXE == 'Masculin', 1),
                    else_=0
                )
            ).label('masculin'),
            func.sum(
                case(
                    (
                        and_(
                            Electeur.DATENAISS.isnot(None),
                            func.months_between(func.current_date(), Electeur.DATENAISS) / 12 < 34
                        ),
                        1
                    ),
                    else_=0
                )
            ).label('age_inf_34')
        ).join(Bv, Electeur.CODE_BV == Bv.CODE_BV)\
         .join(CV, Bv.CODE_CV == CV.CODE_CV)\
         .join(Fokontany, CV.CODE_FOKONTANY == Fokontany.CODE_FOKONTANY)\
         .join(Commune, Fokontany.CODE_COMMUNE == Commune.CODE_COMMUNE)\
         .join(DistrictModel, Commune.CODE_DISTRICT == DistrictModel.code_district)\
         .filter(DistrictModel.code_district == int(district))
        
        result = query.first()
        
        if result:
            stats = {
                'total': result[0] or 0,
                'feminin': result[1] or 0,
                'masculin': result[2] or 0,
                'age_inf_34': result[3] or 0
            }
            return {'success': True, 'stats': stats}
        else:
            return {'success': True, 'stats': {'total': 0, 'feminin': 0, 'masculin': 0, 'age_inf_34': 0}}
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {'success': False, 'error': str(e)}
