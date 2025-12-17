from pyramid.view import view_config
from pyramid.httpexceptions import HTTPFound
from pyramid.response import Response
from sqlalchemy import and_
import logging
from ...models.models import Anomalieelecteur, Commune, District, Region, Fokontany, CV, Bv
from ...models.db_session import DBSessionManager


log = logging.getLogger(__name__)

@view_config(route_name='anomalie', renderer='templates/anomalie.jinja2')
def get_anomalie(request):
    session = DBSessionManager.get_session()

    def format_date(value):
        if value:
            return value.strftime('%d/%m/%Y')
        return ""

    def safe_value(value):
        return value if value is not None else ""

    try:
        anomalie_info = []
        num_results = 0

        if request.method == 'POST':
            first_name = request.params.get('first_name', '').strip()
            last_name = request.params.get('last_name', '').strip()
            cin = request.params.get('cin', '').strip()
            card_number = request.params.get('card_number', '').strip()

            log.info(f"Received search parameters - first_name: {first_name}, last_name: {last_name}, cin: {cin}, card_number: {card_number}")

            query = session.query(Anomalieelecteur)

            # Appliquer les filtres seulement si les paramètres ne sont pas vides
            if first_name:
                log.info(f"Filtering by first_name: {first_name}")
                query = query.filter(Anomalieelecteur.NOMELECT.ilike(f"%{first_name}%"))
            if last_name:
                log.info(f"Filtering by last_name: {last_name}")
                query = query.filter(Anomalieelecteur.PRENOMELECT.ilike(f"%{last_name}%"))
            if cin:
                log.info(f"Filtering by cin: {cin}")
                query = query.filter(Anomalieelecteur.CINELECT.ilike(f"%{cin}%"))
            if card_number:
                log.info(f"Filtering by card_number: {card_number}")
                query = query.filter(Anomalieelecteur.NUM_FEUILLET.ilike(f"%{card_number}%"))  # Corrigé ici

            log.info("Query before joins: %s", str(query))

            # Joins et colonnes supplémentaires
            query = query.outerjoin(Bv, Anomalieelecteur.CODE_BV == Bv.CODE_BV
                               ).outerjoin(CV, Bv.CODE_CV == CV.CODE_CV
                                      ).outerjoin(Fokontany, CV.CODE_FOKONTANY == Fokontany.CODE_FOKONTANY
                                             ).outerjoin(Commune, Fokontany.CODE_COMMUNE == Commune.CODE_COMMUNE
                                                    ).outerjoin(District, Commune.CODE_DISTRICT == District.code_district
                                                           ).outerjoin(Region, District.code_region == Region.CODE_REGION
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

            log.info("Final query: %s", str(query))

            results = query.all()
            log.info(f"Number of results: {len(results)}")

            formatted_results = []

            for result in results:
                anomalie_electeur = result[0]

                if anomalie_electeur:
                    # Code pour traiter les résultats valides
                    formatted_result = (
                        Anomalieelecteur(
                            CINELECT=safe_value(anomalie_electeur.CINELECT),
                            NOMELECT=safe_value(anomalie_electeur.NOMELECT),
                            PRENOMELECT=safe_value(anomalie_electeur.PRENOMELECT),
                            NUM_FEUILLET=safe_value(anomalie_electeur.NUM_FEUILLET),  # Corrigé ici
                            DATENAISS=format_date(anomalie_electeur.DATENAISS),
                            ADRESSE=safe_value(anomalie_electeur.ADRESSE),
                            NUM_SERIE_CIN=safe_value(anomalie_electeur.NUM_SERIE_CIN),
                            ETAT=safe_value(anomalie_electeur.ETAT),
                            NEVERS=safe_value(anomalie_electeur.NEVERS),
                            LIEUNAISS=safe_value(anomalie_electeur.LIEUNAISS),
                            SEXE=safe_value(anomalie_electeur.SEXE),
                            OBSERVATION=safe_value(anomalie_electeur.OBSERVATION),
                            NOMPEREELECT=safe_value(anomalie_electeur.NOMPEREELECT),
                            NOMMEREELECT=safe_value(anomalie_electeur.NOMMEREELECT),
                            PROFESSION=safe_value(anomalie_electeur.PROFESSION)
                        ),
                        *result[1:]  # Les autres colonnes ajoutées avec add_columns()
                    )
                    formatted_results.append(formatted_result)
                else:
                    log.warning("Anomalieelecteur is None for a result row. Full result: %s", result)

            anomalie_info = formatted_results
            num_results = len(anomalie_info)

        return {'results': anomalie_info, 'num_results': num_results}

    except Exception as e:
        log.error(f"An error occurred: {e}")
        return Response("An error occurred while processing your request.", status=500)

    finally:
        DBSessionManager.remove_session()
