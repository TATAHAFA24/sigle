from pyramid.view import view_config
from pyramid.httpexceptions import HTTPFound
from pyramid.response import Response
from ...models.models import Electeur, Commune, District, Region, Bv, CV, Fokontany, User
from ...models.db_session import DBSessionManager
import json
from sqlalchemy.exc import SQLAlchemyError
import logging

@view_config(route_name='update_commune', renderer='templates/commune.jinja2')
def update_commune(request):
    # Vous pouvez passer des données au template sous forme de dictionnaire si nécessaire
    return {}

@view_config(route_name='get_regionsCirc', renderer='json')
def get_regionsCirc(request):
    session = DBSessionManager.get_session()  # Obtenez la session
    regions = session.query(Region).all()
    return [{'code': region.CODE_REGION, 'libelle': region.LIBELLE_REGION} for region in regions]

@view_config(route_name='get_districtsCirc', renderer='json')
def get_districtsCirc(request):
    region_code = request.matchdict.get('region_code')
    session = DBSessionManager.get_session()  # Obtenez la session
    # Filtrage en utilisant `District.code_region`
    districts = session.query(District).filter(District.code_region == region_code).all()
    return [{'code': district.code_district, 'libelle': district.libelle_district} for district in districts]

@view_config(route_name='get_communesCirc', renderer='json')
def get_communesCirc(request):
    district_code = request.matchdict.get('district_code')
    session = DBSessionManager.get_session()  # Obtenez la session
    # Filtrage en utilisant `Commune.CODE_DISTRICT`
    communes = session.query(Commune).filter(Commune.CODE_DISTRICT == district_code).all()
    return [{'code': commune.CODE_COMMUNE, 'libelle': commune.LIBELLE_COMMUNE} for commune in communes]


# Configuration du logger
logging.basicConfig(level=logging.DEBUG)
log = logging.getLogger(__name__)
@view_config(route_name='add_commune', renderer='json', request_method='POST')
def add_commune(request):
    data = request.json_body
    libelle = data.get('libelle')
    maire = data.get('maire')
    district_code = data.get('district_code')

    log.debug(f"Received data: libelle={libelle}, maire={maire}, district_code={district_code}")

    if not libelle or not maire or not district_code:
        return Response(
            json.dumps({'error': 'Libellé, maire et code district sont requis'}),
            status=400,
            content_type='application/json; charset=utf-8'
        )

    try:
        session = DBSessionManager.get_session()

        # Vérifiez si le district_code existe dans la base de données
        district = session.query(District).filter(District.code_district == district_code).first()
        if not district:
            return Response(
                json.dumps({'error': 'Le code district fourni n\'existe pas'}),
                status=400,
                content_type='application/json; charset=utf-8'
            )

        last_commune = session.query(Commune).order_by(Commune.CODE_COMMUNE.desc()).first()
        if last_commune:
            nouveau_code = str(int(last_commune.CODE_COMMUNE) + 1).zfill(6)
        else:
            nouveau_code = '000001'

        new_commune = Commune(
            CODE_COMMUNE=nouveau_code,
            LIBELLE_COMMUNE=libelle,
            MAIRE_COMMUNE=maire,
            CODE_DISTRICT=district_code
        )

        session.add(new_commune)
        session.commit()

        return Response(
            json.dumps({'message': 'Commune ajoutée avec succès', 'nouveau_code': nouveau_code}),
            content_type='application/json; charset=utf-8'
        )
    except SQLAlchemyError as e:
        log.error(f"Database error: {e}")
        session.rollback()
        return Response(
            json.dumps({'error': str(e)}),
            status=500,
            content_type='application/json; charset=utf-8'
        )