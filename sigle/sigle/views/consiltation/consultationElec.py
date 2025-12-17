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


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, decimal.Decimal):
            return float(obj)
        return super(DecimalEncoder, self).default(obj)

@view_config(route_name='consultationElec', renderer='templates/consultationElecteur.jinja2')
def consultationElec(request):
    return {}

@view_config(route_name='get_regionsElect', renderer='json')
def get_regions(request):
    try:
        session = DBSessionManager.get_session()
        regions = session.query(Region).all()
        return [{'code': region.CODE_REGION, 'libelle': region.LIBELLE_REGION} for region in regions]
    except SQLAlchemyError as e:
        logger.error(f"Erreur lors de la récupération des régions : {e}")
        return {'error': f"Erreur lors de la récupération des régions : {str(e)}"}
    finally:
        session.close()

@view_config(route_name='get_districtElect', renderer='json')
def get_districts(request):
    code_region = request.matchdict.get('region_code')
    if not code_region:
        return {'error': 'Le code de région est requis'}

    try:
        session = DBSessionManager.get_session()
        districts = session.query(District).filter(District.code_region == code_region).all()
        return [{'code': district.code_district, 'libelle': district.libelle_district} for district in districts]
    except SQLAlchemyError as e:
        logger.error(f"Erreur lors de la récupération des districts : {e}")
        return {'error': f"Erreur lors de la récupération des districts : {str(e)}"}
    finally:
        session.close()

@view_config(route_name='get_communeElect', renderer='json')
def get_communes(request):
    code_district = request.matchdict.get('district_code')
    if not code_district:
        return {'error': 'Le code de district est requis'}

    try:
        session = DBSessionManager.get_session()
        communes = session.query(Commune).filter(Commune.CODE_DISTRICT == code_district).all()
        return [{'CODE_COMMUNE': commune.CODE_COMMUNE, 'LIBELLE_COMMUNE': commune.LIBELLE_COMMUNE} for commune in communes]
    except SQLAlchemyError as e:
        logger.error(f"Erreur lors de la récupération des communes : {e}")
        return {'error': f"Erreur lors de la récupération des communes : {str(e)}"}
    finally:
        session.close()

@view_config(route_name='get_fokontanesElect', renderer='json')
def get_fokontanes(request):
    code_commune = request.matchdict.get('commune_code')
    if not code_commune:
        return {'error': 'Le code de commune est requis'}

    try:
        session = DBSessionManager.get_session()
        fokontanes = session.query(Fokontany).filter(Fokontany.CODE_COMMUNE == code_commune).all()
        return [{'CODE_FOKONTANY': fokontany.CODE_FOKONTANY, 'LIBELLE_FOKONTANY': fokontany.LIBELLE_FOKONTANY} for fokontany in fokontanes]
    except SQLAlchemyError as e:
        logger.error(f"Erreur lors de la récupération des fokontanies : {e}")
        return {'error': f"Erreur lors de la récupération des fokontanies : {str(e)}"}
    finally:
        session.close()


@view_config(route_name='search_electeurs', renderer='json')
def search_electeurs(request):
    db_session = DBSessionManager.get_session()

    try:
        search_data = request.json

        logger.info("Données de recherche : %s", search_data)

        filters = []
        params = {}

        if search_data.get('fokontany_code'):
            filters.append('fokontany."CODE_FOKONTANY" = :CODE_FOKONTANY')
            params['CODE_FOKONTANY'] = search_data['fokontany_code']

        # Si num_carnet_radiation est fourni, recherche uniquement dans la table radiationelecteur
        if search_data.get('num_carnet_radiation'):
            filters.append('radiationelecteur."NUM_CARNET" LIKE :NUM_CARNET_RADIATION')
            params['NUM_CARNET_RADIATION'] = f"%{search_data['num_carnet_radiation']}%"

            query = f"""
            SELECT *
            FROM radiationelecteur
            WHERE {' AND '.join(filters)}
            """

            logger.info("Exécution de la requête : %s avec les paramètres : %s", query, params)

            result = db_session.execute(text(query), params)
        else:
            # Autres champs à vérifier seulement si num_carnet_radiation n'est pas rempli
            for key, db_column in {
                'nom': 'NOMELECT',
                'prenom': 'PRENOMELECT',
                'cin': 'CINELECT',
                'numero_feuillet': 'NUM_FEUILLET',
                'adresse': 'ADRESSE'
            }.items():
                value = search_data.get(key)
                if value:
                    filters.append(f'electeur."{db_column}" LIKE :{key.upper()}')
                    params[key.upper()] = f"%{value}%"

            if filters:
                query = f"""
                SELECT electeur.*
                FROM electeur
                LEFT JOIN bv ON electeur."CODE_BV" = bv."CODE_BV"
                LEFT JOIN cv ON bv."CODE_CV" = cv."CODE_CV"
                LEFT JOIN fokontany ON cv."CODE_FOKONTANY" = fokontany."CODE_FOKONTANY"
                WHERE {' AND '.join(filters)}
                """

                logger.info("Exécution de la requête : %s avec les paramètres : %s", query, params)

                result = db_session.execute(text(query), params)
            else:
                logger.warning("Aucun critère de recherche spécifié.")
                return {"error": "Aucun critère de recherche spécifié."}

        # Sérialisation des résultats
        rows = []
        for row in result.fetchall():
            serialized_row = {
                key: (value.isoformat() if isinstance(value, datetime) else (value if value is not None else ''))
                for key, value in zip(result.keys(), row)
            }
            rows.append(serialized_row)

        logger.info("Résultats obtenus : %s", rows)
        return rows
    except Exception as e:
        logger.error("Erreur lors de l'exécution de la requête : %s", e)
        return {"error": str(e)}
    finally:
        db_session.close()





##################################FONCTION POUR LE DETAIL ELECTEUR
@view_config(route_name='get_detailsConsultation', renderer='json')
def get_details(request):
    idfelect = request.params.get('idfelect')

    if not idfelect:
        logger.error('Missing idfelect parameter')  # Log an error
        return {'error': 'Missing idfelect parameter'}

    try:
        # Obtenir la session via DBSessionManager
        session = DBSessionManager.get_session()
        logger.info(f'Fetching details for Electeur ID: {idfelect}')  # Log the start of fetching data

        # Exécuter la requête avec les jointures nécessaires
        electeur_info = session.query(
            Electeur.IDFELECT,
            Electeur.NUM_FEUILLET,
            Electeur.NOMELECT,
            Electeur.PRENOMELECT,
            Electeur.CINELECT,
            Electeur.DATENAISS,
            Electeur.NEVERS,
            Electeur.LIEUDELIV,
            Electeur.NUM_SERIE_CIN,
            Electeur.NOMPEREELECT,
            Electeur.NOMMEREELECT,
            Electeur.NUM_LIGNE,
            Electeur.ADRESSE,
            Electeur.LIEUNAISS,
            Electeur.SEXE,
            Electeur.PROFESSION,
            Electeur.OBSERVATION,
            Electeur.DATEDELIV,
            Electeur.DRECENSEMENT,
            Electeur.DATEMAJ,
            Electeur.ETAT,
            User.NOM_USERINFO,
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
            ).outerjoin(User, Electeur.NUM_USERINFO == User.NUM_USERINFO
            ).outerjoin(Bv, Electeur.CODE_BV == Bv.CODE_BV
            ).outerjoin(CV, Bv.CODE_CV == CV.CODE_CV
            ).outerjoin(Fokontany, CV.CODE_FOKONTANY == Fokontany.CODE_FOKONTANY
            ).outerjoin(Commune, Fokontany.CODE_COMMUNE == Commune.CODE_COMMUNE
            ).outerjoin(District,Commune.CODE_DISTRICT == District.code_district
            ).outerjoin(Region,District.code_region == Region.CODE_REGION
            ).filter(Electeur.IDFELECT == idfelect).first()

        if electeur_info:
            logger.info(f'Electeur info found for ID: {idfelect}')

            # Convertir les données au format dict
            data = {
                'IDFELECT': float(electeur_info.IDFELECT) if isinstance(electeur_info.IDFELECT,
                                                                        Decimal) else electeur_info.IDFELECT,
                'NUM_FEUILLET': electeur_info.NUM_FEUILLET,
                'NOMELECT': electeur_info.NOMELECT,
                'PRENOMELECT': electeur_info.PRENOMELECT,
                'CINELECT': electeur_info.CINELECT,
                'DATENAISS': electeur_info.DATENAISS.isoformat() if electeur_info.DATENAISS else None,
                'PROFESSION': electeur_info.PROFESSION,
                'SEXE': electeur_info.SEXE,
                'DRECENSEMENT': electeur_info.DRECENSEMENT.isoformat() if electeur_info.DRECENSEMENT else None,
                'NEVERS': electeur_info.NEVERS,
                'OBSERVATION': electeur_info.OBSERVATION,
                'LIEUDELIV': electeur_info.LIEUDELIV,
                'NUM_SERIE_CIN': electeur_info.NUM_SERIE_CIN,
                'LIEUNAISS': electeur_info.LIEUNAISS,
                'NOMMEREELECT': electeur_info.NOMMEREELECT,
                'NOMPEREELECT': electeur_info.NOMPEREELECT,
                'ADRESSE': electeur_info.ADRESSE,
                'ETAT': electeur_info.ETAT,
                'NOM_USERINFO': electeur_info.NOM_USERINFO,
                'DATEDELIV': electeur_info.DATEDELIV.isoformat() if electeur_info.DATEDELIV else None,
                'DATEMAJ': electeur_info.DATEMAJ.isoformat() if electeur_info.DATEMAJ else None,
                'NUM_LIGNE': electeur_info.NUM_LIGNE,
                'LIBELLE_BV': electeur_info.LIBELLE_BV,
                'LIBELLE_FOKONTANY': electeur_info.LIBELLE_FOKONTANY,
                'LIBELLE_COMMUNE': electeur_info.LIBELLE_COMMUNE,
                'LIBELLE_DISTRICT': electeur_info.libelle_district,
                'LIBELLE_REGION': electeur_info.LIBELLE_REGION,
                'CODE_REGION': electeur_info.CODE_REGION,
                'code_district': electeur_info.code_district,
                'CODE_COMMUNE': electeur_info.CODE_COMMUNE,
                'CODE_FOKONTANY': electeur_info.CODE_FOKONTANY,
                'CODE_BV': electeur_info.CODE_BV,
            }

            # Log the final data being returned
            logger.info(f'Returning data for Electeur ID: {idfelect}')
            return data

        logger.warning(f'No electeur found for ID: {idfelect}')  # Log a warning when no result
        return {'error': 'Electeur not found'}

    except NoResultFound:
        logger.error(f'No result found for Electeur ID: {idfelect}')  # Log an error for no results
        return {'error': 'No result found'}
    except Exception as e:
        logger.exception(f'Error fetching details for Electeur ID: {idfelect}')  # Log exception details
        return {'error': str(e)}





    ###############################################FONCTION POUR LE EDIT ELECTEUR

@view_config(route_name='get_edit_electeur', request_method='GET', renderer='json')
def get_edit_electeur(request):
    idfelect = request.params.get('idfelect')
    if not idfelect:
        return {'error': 'Missing idfelect parameter'}

    try:
        # Obtenir la session via DBSessionManager
        session = DBSessionManager.get_session()

        # Exécuter la requête avec les jointures nécessaires
        electeur_info = session.query(
            Electeur.IDFELECT,
            Electeur.NUM_FEUILLET,
            Electeur.NOMELECT,
            Electeur.PRENOMELECT,
            Electeur.CINELECT,
            Electeur.DATENAISS,
            Electeur.LIEUDELIV,
            Electeur.NUM_SERIE_CIN,
            Electeur.LIEUNAISS,
            Electeur.NOMMEREELECT,
            Electeur.NUM_LIGNE,
            Electeur.ADRESSE,
            Electeur.DRECENSEMENT,
            Electeur.OBSERVATION,
            Electeur.NOMPEREELECT,
            Electeur.SEXE,
            Electeur.NEVERS,
            DocReference.NUMDOCREFERENCE,
            Electeur.DATESAISIE,
            DocReference.IDFDOCREFERENCE,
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
        ).outerjoin(DocReference, Electeur.IDFDOCREFERENCE == DocReference.IDFDOCREFERENCE
                    ).outerjoin(RadiationElecteur, Electeur.IDFDOCREFERENCE == RadiationElecteur.IDFDOCREFERENCE
                                ).outerjoin(Bv, Electeur.CODE_BV == Bv.CODE_BV
                                            ).outerjoin(CV, Bv.CODE_CV == CV.CODE_CV
                                                        ).outerjoin(Fokontany,
                                                                    CV.CODE_FOKONTANY == Fokontany.CODE_FOKONTANY
                                                                    ).outerjoin(Commune,
                                                                                Fokontany.CODE_COMMUNE == Commune.CODE_COMMUNE
                                                                                ).outerjoin(District,
                                                                                            Commune.CODE_DISTRICT == District.code_district
                                                                                            ).outerjoin(Region,
                                                                                                        District.code_region == Region.CODE_REGION
                                                                                                        ).filter(
            Electeur.IDFELECT == idfelect).first()

        if electeur_info:
            def format_date(date):
                return date.strftime('%d %B %Y') if date else None
            # Convertir les données au format dict et gérer les Decimal et datetime
            data = {
                'IDFELECT': float(electeur_info.IDFELECT) if isinstance(electeur_info.IDFELECT, Decimal) else electeur_info.IDFELECT,
                'NUM_FEUILLET': electeur_info.NUM_FEUILLET,
                'NOMELECT': electeur_info.NOMELECT,
                'NEVERS': electeur_info.NEVERS,
                'SEXE': electeur_info.SEXE,
                'PRENOMELECT': electeur_info.PRENOMELECT,
                'CINELECT': electeur_info.CINELECT,
                'DATENAISS': electeur_info.DATENAISS.isoformat() if electeur_info.DATENAISS else None,
                'LIEUDELIV': electeur_info.LIEUDELIV,
                'NUM_SERIE_CIN': electeur_info.NUM_SERIE_CIN,
                'OBSERVATION': electeur_info.OBSERVATION,
                'LIEUNAISS': electeur_info.LIEUNAISS,
                'NOMMEREELECT': electeur_info.NOMMEREELECT,
                'DRECENSEMENT': electeur_info.DRECENSEMENT.isoformat() if electeur_info.DRECENSEMENT else None,
                'NOMPEREELECT': electeur_info.NOMPEREELECT,
                'ADRESSE': electeur_info.ADRESSE,
                'NUM_LIGNE': electeur_info.NUM_LIGNE,
                'LIBELLE_BV': electeur_info.LIBELLE_BV,
                'LIBELLE_FOKONTANY': electeur_info.LIBELLE_FOKONTANY,
                'LIBELLE_COMMUNE': electeur_info.LIBELLE_COMMUNE,
                'LIBELLE_DISTRICT': electeur_info.libelle_district,
                'LIBELLE_REGION': electeur_info.LIBELLE_REGION,
                'CODE_REGION': electeur_info.CODE_REGION,
                'code_district': electeur_info.code_district,
                'CODE_COMMUNE': electeur_info.CODE_COMMUNE,
                'CODE_FOKONTANY': electeur_info.CODE_FOKONTANY,
                'CODE_BV': electeur_info.CODE_BV,
                'DATESAISIE': electeur_info.DATESAISIE.isoformat() if electeur_info.DATESAISIE else None,
                'DATESAISIE': electeur_info.DATESAISIE.isoformat() if electeur_info.DATESAISIE else None,
                'NUMDOCREFERENCE': electeur_info.NUMDOCREFERENCE,

            }
            return data

        return {'error': 'Electeur not found'}

    except NoResultFound:
        return {'error': 'No result found'}
    except Exception as e:
        return {'error': str(e)}

logger = logging.getLogger(__name__)

@view_config(route_name='update_edit_electeur', request_method='POST', renderer='json')
def update_edit_electeur(request):
    try:
        # Récupération des données JSON du corps de la requête
        data = request.json_body

        # Extraction des champs
        idfelect = data.get('IDFELECT')
        num_feuillet = data.get('NUM_FEUILLET')
        nomelect = data.get('NOMELECT')
        prenomelect = data.get('PRENOMELECT')
        cinelect = data.get('CINELECT')
        datenaiss = data.get('DATENAISS')
        lieudeliv = data.get('LIEUDELIV')
        num_serie_cin = data.get('NUM_SERIE_CIN')
        lieunaiss = data.get('LIEUNAISS')
        nommerelect = data.get('NOMMEREELECT')
        adresse = data.get('ADRESSE')
        observation = data.get('OBSERVATION')
        nompereelect = data.get('NOMPEREELECT')
        nevers = data.get('NEVERS')
        sexe = data.get('SEXE')

        # Log des données avant mise à jour
        logger.info('Mise à jour de l\'électeur avec IDFELECT %s: %s', idfelect, {
            'num_feuillet': num_feuillet,
            'nomelect': nomelect,
            'prenomelect': prenomelect,
            'cinelect': cinelect,
            'datenaiss': datenaiss,
            'lieudeliv': lieudeliv,
            'num_serie_cin': num_serie_cin,
            'lieunaiss': lieunaiss,
            'nommerelect': nommerelect,
            'adresse': adresse,
            'nevers': nevers,
            'sexe': sexe,
            'nompereelect': nompereelect,
            'observation': observation
        })

        # Requête de mise à jour
        query = text(""" 
            UPDATE electeur 
            SET NUM_FEUILLET = :num_feuillet, 
                NOMELECT = :nomelect, 
                PRENOMELECT = :prenomelect, 
                CINELECT = :cinelect, 
                DATENAISS = TO_DATE(:datenaiss, 'DD/MM/YYYY'), 
                LIEUDELIV = :lieudeliv, 
                NUM_SERIE_CIN = :num_serie_cin, 
                LIEUNAISS = :lieunaiss, 
                NOMMEREELECT = :nommerelect, 
                ADRESSE = :adresse, 
                NEVERS = :nevers, 
                OBSERVATION = :observation, 
                SEXE = :sexe, 
                NOMPEREELECT = :nompereelect 
            WHERE IDFELECT = :idfelect 
        """)

        session = DBSessionManager.get_session()
        with session.begin():
            result = session.execute(query, {
                'idfelect': idfelect,
                'num_feuillet': num_feuillet,
                'nomelect': nomelect,
                'prenomelect': prenomelect,
                'cinelect': cinelect,
                'datenaiss': datenaiss,
                'lieudeliv': lieudeliv,
                'num_serie_cin': num_serie_cin,
                'lieunaiss': lieunaiss,
                'nommerelect': nommerelect,
                'nompereelect': nompereelect,
                'sexe': sexe,
                'nevers': nevers,
                'observation': observation,
                'adresse': adresse
            })

            if result.rowcount == 0:
                logger.warning('Aucune ligne mise à jour pour IDFELECT: %s', idfelect)

        # Vérification de la mise à jour
        updated_query = text("SELECT SEXE FROM electeur WHERE IDFELECT = :idfelect")
        updated_result = session.execute(updated_query, {'idfelect': idfelect}).fetchone()
        logger.info('Nouvelle valeur de SEXE pour IDFELECT %s: %s', idfelect, updated_result)

        return {'success': True}

    except Exception as e:
        logger.error('Erreur lors de la mise à jour des données pour IDFELECT %s: %s', idfelect, str(e))
        return {'success': False, 'error': str(e)}


    ################################# pour la radiation
# Configuration de base du logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)



@view_config(route_name='radiationElect', renderer='json')
def radiationElect(request):
    if request.method == 'POST':
        try:
            data = request.json_body

            # Journaliser les données reçues
            logger.info("Données reçues : %s", data)

            idfelect = data.get('IDFELECT')
            motif_radiation = data.get('MotifRadiation')
            date_radiation = data.get('DateRadiation')
            num_carnet = data.get('NumCarnet')

            # Journaliser les valeurs extraites
            logger.info("IDFELECT : %s", idfelect)
            logger.info("MotifRadiation : %s", motif_radiation)
            logger.info("DateRadiation : %s", date_radiation)
            logger.info("NumCarnet : %s", num_carnet)

            if not idfelect or not motif_radiation or not date_radiation or not num_carnet:
                raise ValueError("Tous les champs sont obligatoires.")

            # Obtenir la session via DBSessionManager
            session = DBSessionManager.get_session()
            logger.info("Connexion à la base de données établie")

            # Récupérer les informations complètes de l'électeur
            electeur = session.query(Electeur).filter_by(IDFELECT=idfelect).one_or_none()
            if electeur is None:
                raise ValueError(f"Électeur avec ID {idfelect} est déja radier !")

            logger.info("Électeur trouvé : %s", electeur)

            # Préparer les données pour la table radiationelecteur
            radiationelecteur_data = {
                'IDFELECT': idfelect,
                'IDFDOCREFERENCE': electeur.IDFDOCREFERENCE,
                'NUMELECT': electeur.NUMELECT,
                'NOMELECT': electeur.NOMELECT,
                'PRENOMELECT': electeur.PRENOMELECT,
                'SEXE': electeur.SEXE,
                'DATENAISS': electeur.DATENAISS,
                'NEVERS': electeur.NEVERS,
                'LIEUNAISS': electeur.LIEUNAISS,
                'CINELECT': electeur.CINELECT,
                'DATEDELIV': electeur.DATEDELIV,
                'LIEUDELIV': electeur.LIEUDELIV,
                'ADRESSE': electeur.ADRESSE,
                'NOMPEREELECT': electeur.NOMPEREELECT,
                'NOMMEREELECT': electeur.NOMMEREELECT,
                'NUM_SERIE_CIN': electeur.NUM_SERIE_CIN,
                'NUM_FEUILLET': electeur.NUM_FEUILLET,
                'NUM_USERINFO': electeur.NUM_USERINFO,
                'PROFESSION': electeur.PROFESSION,
                'DATESAISIE': electeur.DATESAISIE,
                'CODE_BV': electeur.CODE_BV,
                'OBSERVATION': motif_radiation,
                'DRADIATION': date_radiation,
                'NUM_CARNET': num_carnet
            }

            # Préparer les données pour la table historiqueelecteur
            historiqueelecteur_data = {
                'IDFELECT': idfelect,
                'IDFDOCREFERENCE': electeur.IDFDOCREFERENCE,
                'NUMELECT': electeur.NUMELECT,
                'NOMELECT': electeur.NOMELECT,
                'PRENOMELECT': electeur.PRENOMELECT,
                'SEXE': electeur.SEXE,
                'DATENAISS': electeur.DATENAISS,
                'NEVERS': electeur.NEVERS,
                'LIEUNAISS': electeur.LIEUNAISS,
                'CINELECT': electeur.CINELECT,
                'DATEDELIV': electeur.DATEDELIV,
                'LIEUDELIV': electeur.LIEUDELIV,
                'ADRESSE': electeur.ADRESSE,
                'NOMPEREELECT': electeur.NOMPEREELECT,
                'NOMMEREELECT': electeur.NOMMEREELECT,
                'NUM_SERIE_CIN': electeur.NUM_SERIE_CIN,
                'NUM_FEUILLET': electeur.NUM_FEUILLET,
                'NUM_USERINFO': electeur.NUM_USERINFO,
                'PROFESSION': electeur.PROFESSION,
                'DATESAISIE': electeur.DATESAISIE,
                'CODE_BV': electeur.CODE_BV,
                'OBSERVATION': motif_radiation,
                'DRADIATION': date_radiation
            }

            # Insérer dans la table radiationelecteur
            logger.info("Insertion dans la table radiationelecteur avec les données: %s", radiationelecteur_data)
            session.execute(
                insert(RadiationElecteur).values(radiationelecteur_data)
            )

            # Insérer dans la table historiqueelecteur
            logger.info("Insertion dans la table historiqueelecteur avec les données: %s", historiqueelecteur_data)
            session.execute(
                insert(HistoriqueElecteur).values(historiqueelecteur_data)
            )

            # Supprimer l'électeur de la table electeur
            logger.info("Suppression de l'électeur avec IDFELECT: %s", idfelect)
            session.query(Electeur).filter_by(IDFELECT=idfelect).delete()

            # Valider la transaction
            session.commit()

            return Response(json.dumps({'message': 'Radiation réussie !', 'id': idfelect}),
                            status=200)

        except ValueError as ve:
            logger.error("Erreur de validation : %s", ve)
            return Response(json.dumps({'error': str(ve)}), status=400)
        except SQLAlchemyError as e:
            logger.error("Erreur SQLAlchemy :", exc_info=True)
            return Response(json.dumps({'error': 'A database error occurred.'}), status=500)
        except Exception as e:
            logger.error("Erreur inattendue :", exc_info=True)
            return Response(json.dumps({'error': 'An unexpected error occurred.'}), status=500)

    if request.method == 'GET':
        idfelect = request.matchdict.get('idfelect')
        return Response(json.dumps({'idfelect': idfelect}), status=200)

    return {}










