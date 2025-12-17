from pyramid.httpexceptions import HTTPFound
from pyramid.view import view_config
from pyramid.response import Response
from ..models.models import Region, District, Commune, Fokontany, DispatchCarnet, DocReference, Compteur
from ..models.db_session import DBSessionManager
from datetime import datetime
from sqlalchemy import func
import json

@view_config(route_name='districts_api', renderer='json')
def districts_api(request):
    session = DBSessionManager.get_session()
    region_code = request.params.get('region')
    districts = session.query(District).filter_by(code_region=region_code).all()
    result = [{'code_district': d.code_district, 'libelle_district': d.libelle_district} for d in districts]
    return result

@view_config(route_name='communes_api', renderer='json')
def communes_api(request):
    session = DBSessionManager.get_session()
    district_code = request.params.get('district')
    communes = session.query(Commune).filter_by(CODE_DISTRICT=district_code).all()
    result = [{'CODE_COMMUNE': c.CODE_COMMUNE, 'LIBELLE_COMMUNE': c.LIBELLE_COMMUNE} for c in communes]
    return result

@view_config(route_name='fokontanies_api', renderer='json')
def fokontanies_api(request):
    session = DBSessionManager.get_session()
    commune_code = request.params.get('commune')
    fokontanies = session.query(Fokontany).filter_by(CODE_COMMUNE=commune_code).all()
    result = [{'CODE_FOKONTANY': f.CODE_FOKONTANY, 'LIBELLE_FOKONTANY': f.LIBELLE_FOKONTANY} for f in fokontanies]
    return result

@view_config(route_name='gestion_carnet', renderer='templates/gestion_carnet.jinja2')
def gestion_carnet(request):
    session = DBSessionManager.get_session()

    regions = session.query(Region).all()
    districts = []
    communes = []
    fokontanies = []
    success_message = None
    error_message = None

    if 'region' in request.GET:
        selected_region = request.GET['region']
        districts = session.query(District).filter(District.code_region == selected_region).all()

    if 'district' in request.GET:
        selected_district = request.GET['district']
        communes = session.query(Commune).filter(Commune.CODE_DISTRICT == selected_district).all()

    if 'commune' in request.GET:
        selected_commune = request.GET['commune']
        fokontanies = session.query(Fokontany).filter(Fokontany.CODE_COMMUNE == selected_commune).all()

    if request.method == 'POST':
        fokontany = request.POST.get('fokontany')
        try:

            nbr_recu = int(request.POST.get('nbr_recu', 0))
            nbr_dispatch = int(request.POST.get('nbr_dispatch', 0))
            date_dispatch_str = request.POST.get('date_dispatch')
            date_dispatch = datetime.strptime(date_dispatch_str, '%Y-%m-%d')

            # Générer l'IDFDISPATCH avec le suffixe fixe
            suffix = '01'
            idfdispatch = f"{fokontany}{suffix}"

            # Créer un nouveau DispatchCarnet
            dispatch = DispatchCarnet(
                IDFDISPATCH=idfdispatch,
                CODE_FOKONTANY=fokontany,
                NBR_RECU=nbr_recu,
                NBR_DISPATCH=nbr_dispatch,
                DATE_DISPATCH=date_dispatch.strftime('%d/%m/%y')
            )
            session.add(dispatch)
            session.commit()
            request.session.flash('Carnet enregistré avec succès!', 'success')
        except Exception as e:
            session.rollback()
            request.session.flash(f"Erreur lors de l'enregistrement: {str(e)}", 'error')

    # Récupérer les dispatchs pour l'affichage
    dispatches = session.query(DispatchCarnet).all()

    return {
        'regions': regions,
        'districts': districts,
        'communes': communes,
        'fokontanies': fokontanies,
        'dispatches': dispatches,
        'success_message': success_message,
        'error_message': error_message
    }


@view_config(route_name='ajout_doc_reference', renderer='json')
def ajout_doc_reference(request):
    session = DBSessionManager.get_session()
    success_message = None
    error_message = None

    if request.method == 'POST':
        try:
            num_doc_reference = request.POST.get('num_doc_reference')
            date_doc_reference_str = request.POST.get('date_doc_reference')
            compteur_value = int(request.POST.get('compteur'))
            idfdispatch = request.POST.get('idfdispatch')

            if not idfdispatch:
                raise Exception("IDFDISPATCH not provided")

            dispatch_count = len(session.query(DocReference).filter_by(IDFDISPATCH=idfdispatch).all()) + 1
            idfdocreference = f"{idfdispatch}{dispatch_count:04d}"

            dispatch = session.query(DispatchCarnet).filter_by(IDFDISPATCH=idfdispatch).first()
            if not dispatch:
                raise Exception("Dispatch not found")

            doc_reference = DocReference(
                IDFDOCREFERENCE=idfdocreference,
                CODE_FOKONTANY=dispatch.CODE_FOKONTANY,
                NUMDOCREFERENCE=num_doc_reference,
                DATEDOCREFERENCE=datetime.strptime(date_doc_reference_str, '%Y-%m-%d'),
                IDFDISPATCH=idfdispatch
            )
            session.add(doc_reference)
            session.commit()

            max_idf = session.query(func.max(Compteur.IDF)).scalar()
            new_idf = (max_idf or 0) + 1

            compteur = Compteur(
                IDF=new_idf,
                IDFDOCREFERENCE=idfdocreference,
                COMPTEUR=compteur_value
            )
            session.add(compteur)
            session.commit()

            return Response(
                json.dumps({'status': 'success', 'message': 'Numéro du carnet ajouté avec succès!'}),
                status=200,
                content_type='application/json; charset=utf-8'
            )
        except Exception as e:
            session.rollback()
            return Response(
                json.dumps({'status': 'error', 'message': 'Erreur lors de l\'ajout du numéro du carnet: ' + str(e)}),
                status=500,
                content_type='application/json; charset=utf-8'
            )

    return Response(
        json.dumps({'status': 'error', 'message': 'Invalid request method'}),
        status=400,
        content_type='application/json; charset=utf-8'
    )


@view_config(route_name='fokontany_details_api', renderer='json')
def fokontany_details(request):
    session = DBSessionManager.get_session()
    fokontany_code = request.params.get('fokontany')

    if fokontany_code:
        # Récupérer les informations du fokontany
        fokontany = session.query(Fokontany).filter_by(CODE_FOKONTANY=fokontany_code).first()
        if not fokontany:
            return Response('Fokontany not found', status=404)

        # Récupérer tous les DispatchCarnet associés à ce fokontany
        dispatches = session.query(DispatchCarnet).filter_by(CODE_FOKONTANY=fokontany_code).all()

        carnets = []
        latestDetails = None

        # Parcourir chaque dispatch pour récupérer les détails des carnets associés
        for dispatch in dispatches:
            # Convertir DATE_DISPATCH en string
            date_dispatch_str = dispatch.DATE_DISPATCH.strftime('%d/%m/%y') if dispatch.DATE_DISPATCH else None

            # Informations de base à renvoyer pour le pré-remplissage
            carnet_data = {
                'LIBELLE_FOKONTANY': fokontany.LIBELLE_FOKONTANY,
                'IDFDISPATCH': dispatch.IDFDISPATCH,
                'NBR_RECU': dispatch.NBR_RECU,
                'NBR_DISPATCH': dispatch.NBR_DISPATCH,
                'DATE_DISPATCH': date_dispatch_str,
                'NUMDOCREFERENCE': None,
                'DATEDOCREFERENCE': None,
                'REMONTÉ': None,
                'COMPTEUR': None
            }

            # Si aucun DocReference n'est trouvé, ces informations seront toujours renvoyées.
            if not latestDetails:
                latestDetails = carnet_data.copy()

            # Récupérer les informations du DocReference associé
            doc_refs = session.query(DocReference).filter_by(IDFDISPATCH=dispatch.IDFDISPATCH).all()

            # Parcourir chaque doc_ref pour récupérer les détails
            for doc_ref in doc_refs:
                carnet_data['NUMDOCREFERENCE'] = doc_ref.NUMDOCREFERENCE
                carnet_data['IDFDOCREFERENCE'] = doc_ref.IDFDOCREFERENCE
                carnet_data['REMONTÉ'] = doc_ref.REMONTE

                # Convertir DATEDOCREFERENCE en string
                date_doc_ref_str = doc_ref.DATEDOCREFERENCE.strftime(
                    '%d/%m/%y %H:%M:%S') if doc_ref.DATEDOCREFERENCE else None
                carnet_data['DATEDOCREFERENCE'] = date_doc_ref_str

                # Récupérer le compteur associé
                compteur = session.query(Compteur).filter_by(IDFDOCREFERENCE=doc_ref.IDFDOCREFERENCE).first()
                if compteur:
                    carnet_data['COMPTEUR'] = compteur.COMPTEUR

                # Ajouter chaque carnet trouvé à la liste des carnets
                carnets.append(carnet_data.copy())

        # S'assurer que latestDetails est bien renvoyé même s'il n'y a pas de DocReference
        if latestDetails:
            return {
                'latestDetails': latestDetails,
                'carnets': carnets
            }

    return Response('Fokontany not found', status=404)


@view_config(route_name='update_remonte', request_method='POST')
def update_remonte(request):
    # Récupérer idfDocReference depuis le corps de la requête
    remonte = "R"
    try:
        request_data = request.json_body
        idf_doc_reference = request_data.get('idfDocReference')
    except Exception as e:
        #return Response(f'Erreur lors de la récupération des données : {e}', status=400)
        return Response(json.dumps({'status': 'error', 'message': f'Erreur lors de la récupération des données : {e}'}),status=400, content_type='application/json; charset=utf-8')

    if not idf_doc_reference:
        #return Response('idfDocReference manquant.', status=400)
        return Response(json.dumps({'status': 'error', 'message': 'idfDocReference manquant.'}), status=400,content_type='application/json; charset=utf-8')

    print(f"Paramètre reçu : {idf_doc_reference}")

    # Connexion à la base de données
    session = DBSessionManager.get_session()

    # Chercher l'entrée DocReference
    doc_ref = session.query(DocReference).filter_by(IDFDOCREFERENCE=idf_doc_reference).first()

    # Si l'entrée est trouvée, mettre à jour le champ REMONTE
    if doc_ref:
        doc_ref.REMONTE = remonte
        try:
            session.commit()
            return Response(json.dumps({'status': 'success', 'message': 'Mise à jour réussie.'}), status=200,
                            content_type='application/json; charset=utf-8')
        except Exception as e:
            session.rollback()
            return Response(json.dumps({'status': 'error', 'message': f'Erreur lors de la mise à jour : {e}'}),
                            status=500, content_type='application/json; charset=utf-8')
    else:
        return Response(json.dumps({'status': 'error', 'message': 'DocReference non trouvé.'}), status=404,
                        content_type='application/json; charset=utf-8')


@view_config(route_name='delete_dispatchcarnet', request_method='DELETE')
def delete_dispatchcarnet(request):
    idf_dispatch = request.params.get('idfDispatch')

    if not idf_dispatch:
        return Response(json.dumps({'status': 'error', 'message': 'idfDispatch manquant.'}), status=400, content_type='application/json; charset=utf-8')

    session = DBSessionManager.get_session()

    try:
        with session.begin():
            doc_references = session.query(DocReference).filter_by(IDFDISPATCH=idf_dispatch).all()
            for doc_ref in doc_references:
                session.query(Compteur).filter_by(IDFDOCREFERENCE=doc_ref.IDFDOCREFERENCE).delete(synchronize_session='fetch')
                session.delete(doc_ref)
            dispatch = session.query(DispatchCarnet).filter_by(IDFDISPATCH=idf_dispatch).first()
            if dispatch:
                session.delete(dispatch)
        session.commit()
        return Response(json.dumps({'status': 'success', 'message': 'DispatchCarnet et tous les documents associés supprimés avec succès.'}), status=200, content_type='application/json; charset=utf-8')
    except Exception as e:
        session.rollback()
        return Response(json.dumps({'status': 'error', 'message': f'Erreur lors de la suppression : {e}'}), status=500, content_type='application/json; charset=utf-8')


@view_config(route_name='delete_docreference', request_method='DELETE')
def delete_docreference(request):
    idf_doc_reference = request.params.get('idfDocReference')
    session = DBSessionManager.get_session()

    compteur = session.query(Compteur).filter_by(IDFDOCREFERENCE=idf_doc_reference).first()
    if compteur:
        session.delete(compteur)

    doc_ref = session.query(DocReference).filter_by(IDFDOCREFERENCE=idf_doc_reference).first()
    if doc_ref:
        session.delete(doc_ref)
        session.commit()
        return Response(json.dumps({'status': 'success', 'message': 'Suppression réussie.'}), status=200, content_type='application/json; charset=utf-8')

    return Response(json.dumps({'status': 'error', 'message': 'DocReference non trouvé.'}), status=404, content_type='application/json; charset=utf-8')









