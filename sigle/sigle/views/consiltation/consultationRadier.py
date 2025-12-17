import logging
from pyramid.view import view_config
from ...models.models import Electeur, Commune, District, Region, Fokontany, RadiationElecteur, CV, Bv, User,DocReference,HistoriqueElecteur
from ...models.db_session import DBSessionManager
from sqlalchemy.exc import SQLAlchemyError
from pyramid.response import Response
from sqlalchemy.orm.exc import NoResultFound
from sqlalchemy import or_, and_
import json
from decimal import Decimal
from sqlalchemy.orm import aliased
from sqlalchemy.dialects import oracle
from sqlalchemy import text
from datetime import datetime
from sqlalchemy import Column, Numeric, String, ForeignKey
from sqlalchemy.sql.expression import insert


@view_config(route_name='consultationRadier', renderer='templates/consultationElecRadier.jinja2')
def consultationRadier(request):
    session = DBSessionManager.get_session()

    def format_date(value):
        if value:
            return value.strftime('%d/%m/%Y')
        return ""

    try:
        radiation_info = None
        num_results = 0

        if request.method == 'POST':
            first_name = request.params.get('first_name', '').strip()
            last_name = request.params.get('last_name', '').strip()
            cin = request.params.get('cin', '').strip()
            card_number = request.params.get('card_number', '').strip()

            query = session.query(RadiationElecteur)

            if first_name:
                query = query.filter(RadiationElecteur.NOMELECT.ilike(f"%{first_name}%"))
            if last_name:
                query = query.filter(RadiationElecteur.PRENOMELECT.ilike(f"%{last_name}%"))
            if cin:
                query = query.filter(RadiationElecteur.CINELECT.ilike(f"%{cin}%"))
            if card_number:
                query = query.filter(RadiationElecteur.NUM_CARNET.ilike(f"%{card_number}%"))

            query = query.join(Bv, RadiationElecteur.CODE_BV == Bv.CODE_BV
                               ).join(CV, Bv.CODE_CV == CV.CODE_CV
                                      ).join(Fokontany, CV.CODE_FOKONTANY == Fokontany.CODE_FOKONTANY
                                             ).join(Commune, Fokontany.CODE_COMMUNE == Commune.CODE_COMMUNE
                                                    ).join(District, Commune.CODE_DISTRICT == District.code_district
                                                           ).join(Region, District.code_region == Region.CODE_REGION
                                                                  ).add_columns(
                Bv.LIBELLE_BV,
                Bv.CODE_BV,
                Fokontany.LIBELLE_FOKONTANY,
                Fokontany.CODE_FOKONTANY,
                Commune.LIBELLE_COMMUNE,
                Commune.CODE_COMMUNE,
                District.libelle_district,
                District.code_district,
                Region.LIBELLE_REGION,
                Region.CODE_REGION
            )

            results = query.all()
            formatted_results = []
            for result in results:
                radiation_electeur = result[0]
                formatted_result = (
                    RadiationElecteur(
                        CINELECT=radiation_electeur.CINELECT,
                        NOMELECT=radiation_electeur.NOMELECT,
                        PRENOMELECT=radiation_electeur.PRENOMELECT,
                        NUM_CARNET=radiation_electeur.NUM_CARNET,
                        DATENAISS=format_date(radiation_electeur.DATENAISS),
                        DRADIATION=format_date(radiation_electeur.DRADIATION),
                        ADRESSE=radiation_electeur.ADRESSE,
                        NUM_FEUILLET=radiation_electeur.NUM_FEUILLET,
                        NUM_SERIE_CIN=radiation_electeur.NUM_SERIE_CIN,
                        ETAT=radiation_electeur.ETAT,
                        NEVERS=radiation_electeur.NEVERS,
                        LIEUNAISS=radiation_electeur.LIEUNAISS,
                        SEXE=radiation_electeur.SEXE,
                        OBSERVATION=radiation_electeur.OBSERVATION,
                        NOMPEREELECT=radiation_electeur.NOMPEREELECT,
                        NOMMEREELECT=radiation_electeur.NOMMEREELECT,
                        PROFESSION=radiation_electeur.PROFESSION
                    ),
                    *result[1:]
                )
                formatted_results.append(formatted_result)

            radiation_info = formatted_results
            num_results = len(radiation_info)

        return {'results': radiation_info, 'num_results': num_results}

    finally:
        DBSessionManager.remove_session()







