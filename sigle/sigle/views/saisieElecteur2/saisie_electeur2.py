from pyramid.view import view_config
from ...models.models import User,Region, District, Commune, Fokontany, CV, Bv, ElecteurTemp, DocReference, Compteur, Electeur
from ...models.db_session import DBSessionManager
from pyramid.httpexceptions import HTTPFound
from datetime import datetime
from sqlalchemy import text

# Fetch Regions
@view_config(route_name='api_regions2', renderer='json')
def api_regions(request):
    session = DBSessionManager.get_session()
    regions = session.query(Region).all()
    return [{'CODE_REGION': r.CODE_REGION, 'LIBELLE_REGION': r.LIBELLE_REGION} for r in regions]

# Fetch Districts by Region
@view_config(route_name='api_districts2', renderer='json')
def api_districts(request):
    region_code = request.params.get('region')
    session = DBSessionManager.get_session()
    districts = session.query(District).filter_by(code_region=region_code).all()
    return [{'code_district': d.code_district, 'libelle_district': d.libelle_district} for d in districts]

# Fetch Communes by District
@view_config(route_name='api_communes2', renderer='json')
def api_communes(request):
    district_code = request.params.get('district')
    session = DBSessionManager.get_session()
    communes = session.query(Commune).filter_by(CODE_DISTRICT=district_code).all()
    return [{'CODE_COMMUNE': c.CODE_COMMUNE, 'LIBELLE_COMMUNE': c.LIBELLE_COMMUNE} for c in communes]

# Fetch Fokontany by Commune
@view_config(route_name='api_fokontany2', renderer='json')
def api_fokontany(request):
    commune_code = request.params.get('commune')
    session = DBSessionManager.get_session()
    fokontanies = session.query(Fokontany).filter_by(CODE_COMMUNE=commune_code).all()
    return [{'CODE_FOKONTANY': f.CODE_FOKONTANY, 'LIBELLE_FOKONTANY': f.LIBELLE_FOKONTANY} for f in fokontanies]

# Fetch CVs by Fokontany
@view_config(route_name='api_cvs2', renderer='json')
def api_cvs(request):
    fokontany_code = request.params.get('fokontany')
    session = DBSessionManager.get_session()
    cvs = session.query(CV).filter_by(CODE_FOKONTANY=fokontany_code).all()
    return [{'CODE_CV': cv.CODE_CV, 'LIBELLE_CV': cv.LIBELLE_CV} for cv in cvs]

# Fetch BVs by CV
@view_config(route_name='api_bvs2', renderer='json')
def api_bvs(request):
    cv_code = request.params.get('cv')
    session = DBSessionManager.get_session()
    bvs = session.query(Bv).filter_by(CODE_CV=cv_code).all()
    return [{'CODE_BV': bv.CODE_BV, 'LIBELLE_BV': bv.LIBELLE_BV} for bv in bvs]

# Fetch Carnets by Fokontany
@view_config(route_name='api_carnets_retournes2', renderer='json')
def api_carnets_retournes(request):
    fokontany_code = request.params.get('fokontany')
    session = DBSessionManager.get_session()
    carnets = session.query(DocReference).filter_by(CODE_FOKONTANY=fokontany_code, REMONTE='R').all()
    return [{'IDFDOCREFERENCE': carnet.IDFDOCREFERENCE, 'NUMDOCREFERENCE': carnet.NUMDOCREFERENCE,
             'DATEDOCREFERENCE': carnet.DATEDOCREFERENCE.strftime('%d/%m/%y') if carnet.DATEDOCREFERENCE else None} for carnet in carnets]

# Fetch Compteur by IDFDOCREFERENCE
@view_config(route_name='api_compteur2', renderer='json')
def api_compteur(request):
    doc_reference_id = request.params.get('docReference')
    session = DBSessionManager.get_session()

    # Fetch the compteur for the given IDFDOCREFERENCE
    compteur = session.query(Compteur).filter_by(IDFDOCREFERENCE=doc_reference_id).first()

    # Fetch the latest NUM_LIGNE from ELECTEURTEMP
    latest_num_ligne = session.query(ElecteurTemp.NUM_LIGNE).filter_by(IDFDOCREFERENCE=doc_reference_id).order_by(
        ElecteurTemp.NUM_LIGNE.desc()).first()

    print("compteur = " + str(compteur) + " latest_num_ligne = " + str(latest_num_ligne))

    if compteur and latest_num_ligne:
        # Convert NUM_LIGNE to integer before performing subtraction
        num_ligne_value = int(latest_num_ligne.NUM_LIGNE)
        decompte_value = compteur.COMPTEUR - num_ligne_value
        return {
            'COMPTEUR': compteur.COMPTEUR,
            'DECOMPTE': decompte_value,
            'NUM_LIGNE': num_ligne_value
        }
    elif compteur:
        return {
            'COMPTEUR': compteur.COMPTEUR,
            'DECOMPTE': compteur.COMPTEUR,  # No NUM_LIGNE, so COMPTEUR itself is the decompte
            'NUM_LIGNE': None
        }
    return {
        'COMPTEUR': None,
        'DECOMPTE': None,
        'NUM_LIGNE': None
    }

def get_next_id(session):
    max_id = session.query(ElecteurTemp.IDFELECT).order_by(ElecteurTemp.IDFELECT.desc()).first()
    return (max_id[0] + 1) if max_id else 1

@view_config(route_name='saisieE2', renderer='templates/saisie_electeur2.jinja2', request_method='GET')
def saisir_electeur(request):
    session = DBSessionManager.get_session()
    regions = session.query(Region).all()
    years = list(range(1920, 2008))
    return {
        'regions': [{'CODE_REGION': r.CODE_REGION, 'LIBELLE_REGION': r.LIBELLE_REGION} for r in regions],
        'years': years
    }


@view_config(route_name='saisieE2', renderer='templates/saisie_electeur2.jinja2', request_method='POST')
def save_electeur(request):
    session = DBSessionManager.get_session()

    DateInitial = datetime(2024, 12, 1)
    DateFin = datetime(2025, 5, 15)

    # Retrieve form data
    code_bv = request.POST.get('bv')
    nomelect = request.POST.get('nomelect')
    prenomelect = request.POST.get('prenomelect')
    sexe = request.POST.get('sexe')
    datenaiss = request.POST.get('date_naissance')
    nevers = request.POST.get('nevers')
    lieunaiss = request.POST.get('lieu_naissance')
    cinelect = request.POST.get('cin')
    datedeliv = request.POST.get('date_delivrance')
    lieudeliv = request.POST.get('lieu_delivrance')
    profession = request.POST.get('profession')
    adresse = request.POST.get('adresse')
    nompereelect = request.POST.get('nom_pere')
    nommereelect = request.POST.get('nom_mere')
    drecensement = request.POST.get('date_recensement')
    num_serie_cin_part1 = request.POST.get('num_serie_cin_part1')
    num_serie_cin_part2 = request.POST.get('num_serie_cin_part2')
    num_ligne = request.POST.get('numero_ligne')
    idf_docreference = request.POST.get('idf_DocReference')
    observation = request.POST.get('Observation')

    # Validation des dates
    try:
        if datenaiss:
            date_naissance = datetime.strptime(datenaiss, '%Y-%m-%d')
        else:
            date_naissance = None

        if datedeliv:
            date_delivrance = datetime.strptime(datedeliv, '%Y-%m-%d')
        else:
            date_delivrance = None

        if drecensement:
            date_recensement = datetime.strptime(drecensement, '%Y-%m-%d')
        else:
            date_recensement = None

        # Valider si les dates sont correctes
        if date_naissance and date_delivrance:
            if (date_delivrance - date_naissance).days < 3650:  # 10 ans en jours
                raise ValueError("La date de délivrance doit être plus de 10 ans après la date de naissance.")

        if date_recensement:
            if not (DateInitial <= date_recensement <= DateFin):
                raise ValueError("La date du recensement doit être entre 1 Décembre 2024 et 15 Mai 2025.")

        if date_delivrance:
            if (date_delivrance - DateInitial).days < 3650:  # Vérifier si plus de 10 ans après DateInitial
                raise ValueError("La date de délivrance doit être plus de 10 ans après la date initiale.")

    except ValueError as e:
        # Gérer les erreurs de validation
        print(f"Erreur de validation : {e}")
        error_message= str(e)
        request.session.flash(error_message, 'error')
        return HTTPFound(location=request.route_url('saisieE'))

    # Vérification si idf_docreference est None
    if idf_docreference is None:
        print("idf_docreference est None")
        return HTTPFound(location=request.route_url('saisieE'))

    # Récupérer le dernier NUMELECT existant pour ce BV
    dernier_electeur = session.query(Electeur).filter_by(CODE_BV=code_bv).order_by(
        Electeur.NUMELECT.desc()).first()

    if dernier_electeur:
        # Extraire la partie séquentielle (derniers 5 chiffres) du NUMELECT
        dernier_numelect_str = dernier_electeur.NUMELECT[len(code_bv):].strip()  # Retirer le préfixe CODE_BV

        if dernier_numelect_str.isdigit():
            # Incrémenter la partie séquentielle du NUMELECT
            dernier_numelect = int(dernier_numelect_str)  # Convertir en entier
            new_numelect = f"{code_bv}{str(dernier_numelect + 1).zfill(5)}"  # Incrémenter et formater avec zfill
        else:
            raise ValueError(f"NUMELECT ne contient pas un nombre valide : {dernier_electeur.NUMELECT}")

        # Extraire la partie séquentielle de l'IDENTIFIANT après "RALE-24-{code_bv}"
        dernier_identifiant_str = dernier_electeur.IDENTIFIANT[len(f"RALE-24-{code_bv}"):].strip()

        if dernier_identifiant_str.isdigit():
            # Incrémenter la partie séquentielle de l'IDENTIFIANT
            dernier_identifiant = int(dernier_identifiant_str)
            new_identifiant = f"RALE-24-{code_bv}{str(dernier_identifiant + 1)}"
        else:
            raise ValueError(f"IDENTIFIANT ne contient pas un nombre valide : {dernier_electeur.IDENTIFIANT}")
    else:
        # Commencer à "00001" pour NUMELECT et "1" pour IDENTIFIANT si aucun électeur n'est trouvé
        new_numelect = f"{code_bv}00001"
        new_identifiant = f"RALE-24-{code_bv}1"

    # Combiner les deux parties avec le séparateur '/', s'ils sont présents
    if num_serie_cin_part1 and num_serie_cin_part2:
        num_serie_cin = f"{num_serie_cin_part1}/{num_serie_cin_part2}"
    elif num_serie_cin_part1:
        num_serie_cin = num_serie_cin_part1
    else:
        num_serie_cin = None

            # Créer un nouvel enregistrement ElecteurTemp
    new_electeur = Electeur(
        IDFELECT=get_next_id(session),
        CODE_BV=code_bv,
        NUM_USERINFO="33010001",
        IDFDOCREFERENCE=idf_docreference,
        NUMELECT=new_numelect,
        IDENTIFIANT=new_identifiant,
        NOMELECT=nomelect,
        PRENOMELECT=prenomelect,
        SEXE=sexe,
        DATENAISS=datetime.strptime(datenaiss, '%Y-%m-%d') if datenaiss else None,
        NEVERS=nevers,
        LIEUNAISS=lieunaiss,
        CINELECT=cinelect,
        DATEDELIV=datetime.strptime(datedeliv, '%Y-%m-%d') if datedeliv else None,
        LIEUDELIV=lieudeliv,
        PROFESSION=profession,
        ADRESSE=adresse,
        NOMPEREELECT=nompereelect,
        NOMMEREELECT=nommereelect,
        DRECENSEMENT=datetime.strptime(drecensement, '%Y-%m-%d') if drecensement else None,
        NUM_SERIE_CIN=num_serie_cin,
        NUM_LIGNE=num_ligne,
        OBSERVATION=observation,
        VERSION="2.0.0",
        AUTORIZ="0",
        ETAT="Addition",
        DATESAISIE=datetime.now(),
        DATEMAJ=datetime.now()
    )

    # Ajouter à la session et valider la transaction
    try:
        session.add(new_electeur)
        session.commit()
        print("Enregistrement réussi")
        request.session.flash("L'enregistrement a été réussi !", 'success')
    except Exception as e:
        print(f"Erreur lors de l'enregistrement : {e}")
        session.rollback()  # Rollback en cas d'erreur
        request.session.flash("Une erreur est survenue lors de l'enregistrement.", 'error')

    # Rediriger vers la page souhaitée
    return HTTPFound(location=request.route_url('saisieE'))


from sqlalchemy import text


@view_config(route_name='filtrer_electeurs2', renderer='json', request_method='POST')
def filtrer_electeurs(request):
    session = DBSessionManager.get_session()

    # Récupérer les critères du formulaire
    nomelect = request.POST.get('nomelect', '').strip()

    prenomelect = request.POST.get('prenomelect', '').strip()
    date_naissance = request.POST.get('date_naissance', '').strip()
    nevers = request.POST.get('nevers', '').strip()

    # Construire la requête SQL avec des filtres dynamiques
    sql_query = """
    SELECT *
    FROM (
        SELECT ElecteurTemp."IDFELECT" AS "electeur_IDFELECT", 
               ElecteurTemp."CODE_BV" AS "electeur_CODE_BV", 
               ElecteurTemp."NUM_USERINFO" AS "electeur_NUM_USERINFO", 
               ElecteurTemp."IDFDOCREFERENCE" AS "electeur_IDFDOCREFERENCE", 
               ElecteurTemp."NUMELECT" AS "electeur_NUMELECT", 
               ElecteurTemp."IDENTIFIANT" AS "electeur_IDENTIFIANT", 
               ElecteurTemp."NOMELECT" AS "electeur_NOMELECT", 
               ElecteurTemp."PRENOMELECT" AS "electeur_PRENOMELECT", 
               ElecteurTemp."SEXE" AS "electeur_SEXE", 
               ElecteurTemp."DATENAISS" AS "electeur_DATENAISS", 
               ElecteurTemp."NEVERS" AS "electeur_NEVERS", 
               ElecteurTemp."LIEUNAISS" AS "electeur_LIEUNAISS", 
               ElecteurTemp."CINELECT" AS "electeur_CINELECT", 
               ElecteurTemp."DATEDELIV" AS "electeur_DATEDELIV", 
               ElecteurTemp."LIEUDELIV" AS "electeur_LIEUDELIV", 
               ElecteurTemp."PROFESSION" AS "electeur_PROFESSION", 
               ElecteurTemp."ADRESSE" AS "electeur_ADRESSE", 
               ElecteurTemp."NOMPEREELECT" AS "electeur_NOMPEREELECT", 
               ElecteurTemp."NOMMEREELECT" AS "electeur_NOMMEREELECT"
        FROM ElecteurTemp
        WHERE 1=1
    """

    # Conditions dynamiques
    conditions = []
    params = {}

    if nomelect:
        conditions.append("lower(ElecteurTemp.\"NOMELECT\") LIKE lower(:nomelect)")
        params['nomelect'] = f'{nomelect}%'

    if prenomelect:
        conditions.append("lower(ElecteurTemp.\"PRENOMELECT\") LIKE lower(:prenomelect)")
        params['prenomelect'] = f'{prenomelect}%'

    if date_naissance:
        conditions.append("ElecteurTemp.\"DATENAISS\" = :date_naissance")
        params['date_naissance'] = date_naissance  # Assurez-vous que le format de date est correct

    if nevers and nevers != '1920':  # Vérifiez que nevers n'est pas vide ou null
        conditions.append("ElecteurTemp.\"NEVERS\" = :nevers")
        params['nevers'] = nevers

    # Ajouter les conditions à la requête
    if conditions:
        sql_query += " AND " + " AND ".join(conditions)

    sql_query += """
    )
    WHERE ROWNUM <= 10
    """

    # Exécuter la requête
    result = session.execute(text(sql_query), params)

    # Récupérer les résultats
    electeurs = result.fetchall()

    # Préparer les résultats au format JSON
    resultats = []
    for ElecteurTemp in electeurs:
        resultats.append({
            'id': ElecteurTemp.electeur_IDFELECT,
            'code_bv': ElecteurTemp.electeur_CODE_BV,
            'num_userinfo': ElecteurTemp.electeur_NUM_USERINFO,
            'id_doc_reference': ElecteurTemp.electeur_IDFDOCREFERENCE,
            'num_elect': ElecteurTemp.electeur_NUMELECT,
            'identifiant': ElecteurTemp.electeur_IDENTIFIANT,
            'nomelect': ElecteurTemp.electeur_NOMELECT,
            'prenomelect': ElecteurTemp.electeur_PRENOMELECT,
            'sexe': ElecteurTemp.electeur_SEXE,
            'date_naissance': ElecteurTemp.electeur_DATENAISS.strftime('%Y-%m-%d') if ElecteurTemp.electeur_DATENAISS else None,
            'nevers': ElecteurTemp.electeur_NEVERS,
            'lieu_naissance': ElecteurTemp.electeur_LIEUNAISS,
            'cinelect': ElecteurTemp.electeur_CINELECT,
            'date_deliv': ElecteurTemp.electeur_DATEDELIV.strftime('%Y-%m-%d') if ElecteurTemp.electeur_DATEDELIV else None,
            'lieu_deliv': ElecteurTemp.electeur_LIEUDELIV,
            'profession': ElecteurTemp.electeur_PROFESSION,
            'adresse': ElecteurTemp.electeur_ADRESSE,
            'nom_pere': ElecteurTemp.electeur_NOMPEREELECT,
            'nom_mere': ElecteurTemp.electeur_NOMMEREELECT,
        })

    return {'resultats': resultats}

@view_config(route_name='verifier_electeur2', renderer='json', request_method='POST')
def verifier_electeur(request):
    session = DBSessionManager.get_session()

    # Récupérer les critères du formulaire
    nomelect = request.POST.get('nomelect', '').strip()
    prenomelect = request.POST.get('prenomelect', '').strip()
    date_naissance = request.POST.get('date_naissance', '').strip()
    nevers = request.POST.get('nevers', '').strip()
    code_bv = request.POST.get('bv', '').strip()

    # Construire la requête SQL pour vérifier les correspondances exactes
    sql_query = """
        SELECT *
        FROM ElecteurTemp
        WHERE ElecteurTemp."CODE_BV" = :code_bv
        AND lower(ElecteurTemp."NOMELECT") = lower(:nomelect)
    """
    params = {
        'code_bv': code_bv,
        'nomelect': nomelect
    }

    # Ajouter les conditions supplémentaires si présentes
    if date_naissance:
        sql_query += " AND TO_DATE(ElecteurTemp.\"DATENAISS\", 'YYYY-MM-DD') = TO_DATE(:date_naissance, 'YYYY-MM-DD')"
        params['date_naissance'] = date_naissance

    if nevers:
        sql_query += " AND ElecteurTemp.\"NEVERS\" = :nevers"
        params['nevers'] = nevers

    if prenomelect:
        sql_query += " AND lower(ElecteurTemp.\"PRENOMELECT\") = lower(:prenomelect)"
        params['prenomelect'] = prenomelect

    # Exécuter la requête
    result = session.execute(text(sql_query), params)
    electeur = result.fetchone()

    # Si un électeur est trouvé, mettre à jour AUTORIZ dans la table ElecteurTemp
    if electeur:
        session.execute(
            text("""UPDATE ElecteurTemp SET "AUTORIZ" = 1 WHERE "CODE_BV" = :code_bv AND lower("NOMELECT") = lower(:nomelect)"""),
            params
        )
        session.commit()
        return {'existe': True}
    else:
        return {'existe': False}


















