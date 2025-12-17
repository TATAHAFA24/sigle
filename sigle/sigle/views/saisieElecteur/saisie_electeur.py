from pyramid.view import view_config
from ...models.models import User,Region, District, Commune, Fokontany, CV, Bv, ElecteurTemp, DocReference, Compteur, Electeur
from ...models.db_session import DBSessionManager
from pyramid.httpexceptions import HTTPFound
from datetime import datetime
from sqlalchemy import text

# Fetch Regions
@view_config(route_name='api_regions', renderer='json')
def api_regions(request):
    session = DBSessionManager.get_session()
    regions = session.query(Region).all()
    return [{'CODE_REGION': r.CODE_REGION, 'LIBELLE_REGION': r.LIBELLE_REGION} for r in regions]

# Fetch Districts by Region
@view_config(route_name='api_districts', renderer='json')
def api_districts(request):
    region_code = request.params.get('region')
    session = DBSessionManager.get_session()
    districts = session.query(District).filter_by(code_region=region_code).all()
    return [{'code_district': d.code_district, 'libelle_district': d.libelle_district} for d in districts]

# Fetch Communes by District
@view_config(route_name='api_communes', renderer='json')
def api_communes(request):
    district_code = request.params.get('district')
    session = DBSessionManager.get_session()
    communes = session.query(Commune).filter_by(CODE_DISTRICT=district_code).all()
    return [{'CODE_COMMUNE': c.CODE_COMMUNE, 'LIBELLE_COMMUNE': c.LIBELLE_COMMUNE} for c in communes]

# Fetch Fokontany by Commune
@view_config(route_name='api_fokontany', renderer='json')
def api_fokontany(request):
    commune_code = request.params.get('commune')
    session = DBSessionManager.get_session()
    fokontanies = session.query(Fokontany).filter_by(CODE_COMMUNE=commune_code).all()
    return [{'CODE_FOKONTANY': f.CODE_FOKONTANY, 'LIBELLE_FOKONTANY': f.LIBELLE_FOKONTANY} for f in fokontanies]

# Fetch CVs by Fokontany
@view_config(route_name='api_cvs', renderer='json')
def api_cvs(request):
    fokontany_code = request.params.get('fokontany')
    session = DBSessionManager.get_session()
    cvs = session.query(CV).filter_by(CODE_FOKONTANY=fokontany_code).all()
    return [{'CODE_CV': cv.CODE_CV, 'LIBELLE_CV': cv.LIBELLE_CV} for cv in cvs]

# Fetch BVs by CV
@view_config(route_name='api_bvs', renderer='json')
def api_bvs(request):
    cv_code = request.params.get('cv')
    session = DBSessionManager.get_session()
    bvs = session.query(Bv).filter_by(CODE_CV=cv_code).all()
    return [{'CODE_BV': bv.CODE_BV, 'LIBELLE_BV': bv.LIBELLE_BV} for bv in bvs]

# Fetch Carnets by Fokontany
@view_config(route_name='api_carnets_retournes', renderer='json')
def api_carnets_retournes(request):
    fokontany_code = request.params.get('fokontany')
    session = DBSessionManager.get_session()
    carnets = session.query(DocReference).filter_by(CODE_FOKONTANY=fokontany_code, REMONTE='R').all()
    return [{'IDFDOCREFERENCE': carnet.IDFDOCREFERENCE, 'NUMDOCREFERENCE': carnet.NUMDOCREFERENCE,
             'DATEDOCREFERENCE': carnet.DATEDOCREFERENCE.strftime('%d/%m/%y') if carnet.DATEDOCREFERENCE else None} for carnet in carnets]

# Fetch Compteur by IDFDOCREFERENCE
@view_config(route_name='api_compteur', renderer='json')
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

@view_config(route_name='saisieE', renderer='templates/saisie_electeur.jinja2', request_method='GET')
def saisir_electeur(request):
    session = DBSessionManager.get_session()
    regions = session.query(Region).all()
    years = list(range(1920, 2008))
    return {
        'regions': [{'CODE_REGION': r.CODE_REGION, 'LIBELLE_REGION': r.LIBELLE_REGION} for r in regions],
        'years': years
    }


@view_config(route_name='saisieE', renderer='templates/saisie_electeur.jinja2', request_method='POST')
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

        # Valider si les dates sont correctes en années
        def age_on(birthdate, ref_date):
            years = ref_date.year - birthdate.year
            if (ref_date.month, ref_date.day) < (birthdate.month, birthdate.day):
                years -= 1
            return years

        # L'électeur doit avoir au moins 18 ans au 1er décembre 2024
        if date_naissance:
            age_at_initial = age_on(date_naissance, DateInitial)
            if age_at_initial < 18:
                raise ValueError("L'électeur doit avoir au moins 18 ans au 1er décembre 2024.")

        # La date du recensement doit être comprise entre 1 Décembre 2024 et 15 Mai 2025
        if date_recensement:
            if not (DateInitial <= date_recensement <= DateFin):
                raise ValueError("La date du recensement doit être entre 1 Décembre 2024 et 15 Mai 2025.")

        # Si une date de délivrance est fournie, vérifier qu'elle n'est pas antérieure à la date de naissance
        if date_delivrance and date_naissance:
            if date_delivrance < date_naissance:
                raise ValueError("La date de délivrance ne peut pas être antérieure à la date de naissance.")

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

    # Vérification des doublons : Nom + Prénom + CIN + Fokontany
    # Récupérer le CODE_FOKONTANY à partir du CODE_BV via la relation Bv -> CV -> Fokontany
    bv_record = session.query(Bv).filter_by(CODE_BV=code_bv).first()
    code_fokontany = None
    if bv_record and bv_record.cv_rel:
        code_fokontany = bv_record.cv_rel.CODE_FOKONTANY

    if code_fokontany:
        # Vérifier si un électeur avec le même Nom, Prénom, CIN et Fokontany existe déjà
        # Récupérer tous les CODE_BV associés à cette fokontany
        bv_codes_in_fokontany = session.query(Bv.CODE_BV).join(CV).filter(CV.CODE_FOKONTANY == code_fokontany).all()
        bv_codes_list = [bv[0] for bv in bv_codes_in_fokontany]
        
        if bv_codes_list:
            doublon = session.query(ElecteurTemp).filter(
                ElecteurTemp.NOMELECT == nomelect,
                ElecteurTemp.PRENOMELECT == prenomelect,
                ElecteurTemp.CINELECT == cinelect,
                ElecteurTemp.CODE_BV.in_(bv_codes_list)
            ).first()

            if doublon:
                error_message = f"Un électeur avec le même Nom ({nomelect}), Prénom ({prenomelect}), CIN ({cinelect}) existe déjà dans cette fokontany."
                print(f"Doublon détecté : {error_message}")
                request.session.flash(error_message, 'error')
                return HTTPFound(location=request.route_url('saisieE'))

    # Récupérer le dernier NUMELECT existant pour ce BV
    dernier_electeur = session.query(ElecteurTemp).filter_by(CODE_BV=code_bv).order_by(
        ElecteurTemp.NUMELECT.desc()).first()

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
    new_electeur = ElecteurTemp(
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
        request.session.flash("Enregistrement a été réussi !", 'success')
    except Exception as e:
        print(f"Erreur lors de l'enregistrement : {e}")
        session.rollback()  # Rollback en cas d'erreur
        request.session.flash("Une erreur est survenue lors de l'enregistrement.", 'error')

    # Rediriger vers la page souhaitée
    return HTTPFound(location=request.route_url('saisieE'))


from sqlalchemy import text


@view_config(route_name='filtrer_electeurs', renderer='json', request_method='POST')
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
        SELECT electeur."IDFELECT" AS "electeur_IDFELECT", 
               electeur."CODE_BV" AS "electeur_CODE_BV", 
               electeur."NUM_USERINFO" AS "electeur_NUM_USERINFO", 
               electeur."IDFDOCREFERENCE" AS "electeur_IDFDOCREFERENCE", 
               electeur."NUMELECT" AS "electeur_NUMELECT", 
               electeur."IDENTIFIANT" AS "electeur_IDENTIFIANT", 
               electeur."NOMELECT" AS "electeur_NOMELECT", 
               electeur."PRENOMELECT" AS "electeur_PRENOMELECT", 
               electeur."SEXE" AS "electeur_SEXE", 
               electeur."DATENAISS" AS "electeur_DATENAISS", 
               electeur."NEVERS" AS "electeur_NEVERS", 
               electeur."LIEUNAISS" AS "electeur_LIEUNAISS", 
               electeur."CINELECT" AS "electeur_CINELECT", 
               electeur."DATEDELIV" AS "electeur_DATEDELIV", 
               electeur."LIEUDELIV" AS "electeur_LIEUDELIV", 
               electeur."PROFESSION" AS "electeur_PROFESSION", 
               electeur."ADRESSE" AS "electeur_ADRESSE", 
               electeur."NOMPEREELECT" AS "electeur_NOMPEREELECT", 
               electeur."NOMMEREELECT" AS "electeur_NOMMEREELECT"
        FROM electeur
        WHERE 1=1
    """

    # Conditions dynamiques
    conditions = []
    params = {}

    if nomelect:
        conditions.append("lower(electeur.\"NOMELECT\") LIKE lower(:nomelect)")
        params['nomelect'] = f'{nomelect}%'

    if prenomelect:
        conditions.append("lower(electeur.\"PRENOMELECT\") LIKE lower(:prenomelect)")
        params['prenomelect'] = f'{prenomelect}%'

    if date_naissance:
        conditions.append("electeur.\"DATENAISS\" = :date_naissance")
        params['date_naissance'] = date_naissance  # Assurez-vous que le format de date est correct

    if nevers and nevers != '1920':  # Vérifiez que nevers n'est pas vide ou null
        conditions.append("electeur.\"NEVERS\" = :nevers")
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
    for electeur in electeurs:
        resultats.append({
            'id': electeur.electeur_IDFELECT,
            'code_bv': electeur.electeur_CODE_BV,
            'num_userinfo': electeur.electeur_NUM_USERINFO,
            'id_doc_reference': electeur.electeur_IDFDOCREFERENCE,
            'num_elect': electeur.electeur_NUMELECT,
            'identifiant': electeur.electeur_IDENTIFIANT,
            'nomelect': electeur.electeur_NOMELECT,
            'prenomelect': electeur.electeur_PRENOMELECT,
            'sexe': electeur.electeur_SEXE,
            'date_naissance': electeur.electeur_DATENAISS.strftime('%Y-%m-%d') if electeur.electeur_DATENAISS else None,
            'nevers': electeur.electeur_NEVERS,
            'lieu_naissance': electeur.electeur_LIEUNAISS,
            'cinelect': electeur.electeur_CINELECT,
            'date_deliv': electeur.electeur_DATEDELIV.strftime('%Y-%m-%d') if electeur.electeur_DATEDELIV else None,
            'lieu_deliv': electeur.electeur_LIEUDELIV,
            'profession': electeur.electeur_PROFESSION,
            'adresse': electeur.electeur_ADRESSE,
            'nom_pere': electeur.electeur_NOMPEREELECT,
            'nom_mere': electeur.electeur_NOMMEREELECT,
        })

    return {'resultats': resultats}

@view_config(route_name='verifier_electeur', renderer='json', request_method='POST')
def verifier_electeur(request):
    session = DBSessionManager.get_session()

    # Récupérer les critères du formulaire
    nomelect = request.POST.get('nomelect', '').strip()
    print(str(nomelect))
    prenomelect = request.POST.get('prenomelect', '').strip()
    print(str(prenomelect))
    date_naissance = request.POST.get('date_naissance', '').strip()
    nevers = request.POST.get('nevers', '').strip()
    print(str(nevers))
    code_bv = request.POST.get('bv', '').strip()
    print(str(code_bv))

    # Construire la requête SQL pour vérifier les correspondances exactes
    sql_query = """
        SELECT *
        FROM electeur
        WHERE electeur."CODE_BV" = :code_bv
        AND lower(electeur."NOMELECT") = lower(:nomelect)
        """

    # Vérification des conditions de date et de nevers
    params = {
        'code_bv': code_bv,
        'nomelect': nomelect
    }

    # Ajouter une condition pour la date de naissance si elle est présente
    if date_naissance:
        sql_query += " AND TO_DATE(electeur.\"DATENAISS\", 'YYYY-MM-DD') = TO_DATE(:date_naissance, 'YYYY-MM-DD')"
        params['date_naissance'] = date_naissance

    # Ajouter une condition pour nevers si elle est présente
    if nevers:
        sql_query += " AND electeur.\"NEVERS\" = :nevers"
        params['nevers'] = nevers

    # Ajouter une condition pour le prénom si nécessaire
    if prenomelect:
        sql_query += " AND lower(electeur.\"PRENOMELECT\") = lower(:prenomelect)"
        params['prenomelect'] = prenomelect

    # Exécuter la requête
    result = session.execute(text(sql_query), params)
    electeur = result.fetchone()
    print(str(electeur))

    # Si un électeur est trouvé, renvoyer True, sinon False
    if electeur:
        return {'existe': True}
    else:
        return {'existe': False}

















