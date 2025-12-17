def includeme(config):
    config.add_static_view('static', 'static', cache_max_age=3600)
    config.add_route('home', '/')
    config.add_route('login', '/login')
    config.add_route('logout', '/logout')
    config.add_route('menu', '/menu')
    config.add_route('add_user', '/add_user')
    config.add_route('anomalie', '/anomalie')
    config.add_route('vraieanomalie', '/vraieanomalie')
    config.add_route('error', '/error')
    config.add_route('modifieAnomalie', '/modifie_anomalie/{idfelect}')
    config.add_route('get_electeur_info', '/get_electeur_info')
    config.add_route('update_electeur_info', '/update_electeur_info')
    config.add_route('traiteDoublon', '/traiteDoublon')
    config.add_route('get_electeur_details','/get_electeur_details')
    config.add_route('delete_electeur', '/delete_electeur')
    config.add_route('update_commune', '/update_commune')
    config.add_route('get_regionsCirc', '/get_regionsCirc')
    config.add_route('get_districtsCirc', '/get_districtsCirc/{region_code}')
    config.add_route('get_communesCirc', '/get_communesCirc/{district_code}')
    config.add_route('add_commune', '/add_commune')
    config.add_route('consultationElec','/consultationElec')
    config.add_route('get_regionsElect', '/get_regionsElect')
    config.add_route('get_districtElect', '/get_districtElect/{region_code}')
    config.add_route('get_communeElect', '/get_communeElect/{district_code}')
    config.add_route('get_fokontanesElect', '/get_fokontanesElect/{commune_code}')
    config.add_route('search_electeurs', '/search_electeurs')
    config.add_route('get_detailsConsultation','/get_detailsConsultation')
    config.add_route('get_edit_electeur','/get_edit_electeur')
    config.add_route('update_edit_electeur','/update_edit_electeur')
    config.add_route('radiationElect', '/radiationElect/{idfelect}')
    config.add_route('consultationRadier', '/consultationRadier')
    config.add_route('get_electeur_detailsRadier', '/get_electeur_detailsRadier')
    config.add_route('verify_cin','/verify_cin')
    config.add_route('stat', '/stat')
    config.add_route('api_stat', '/api/stat')


    # ANGELIO
    # saisie electeur
    config.add_route('saisieE', '/saisie_electeur')
    config.add_route('api_regions', '/api/regions')
    config.add_route('api_districts', '/api/districts')
    config.add_route('api_communes', '/api/communes')
    config.add_route('api_fokontany', '/api/fokontany')
    config.add_route('api_cvs', '/api/cvs')
    config.add_route('api_bvs', '/api/bvs')
    config.add_route('api_carnets_retournes', '/api/carnets_retournes')
    config.add_route('api_compteur', '/api/compteur')
    config.add_route('filtrer_electeurs', '/api/filtrer_electeurs')
    config.add_route('verifier_electeur', '/api/verifier_electeur')


    # saisie2 electeur
    config.add_route('saisieE2', '/saisie_electeur2')
    config.add_route('api_regions2', '/api/regions2')
    config.add_route('api_districts2', '/api/districts2')
    config.add_route('api_communes2', '/api/communes2')
    config.add_route('api_fokontany2', '/api/fokontany2')
    config.add_route('api_cvs2', '/api/cvs2')
    config.add_route('api_bvs2', '/api/bvs2')
    config.add_route('api_carnets_retournes2', '/api/carnets_retournes2')
    config.add_route('api_compteur2', '/api/compteur2')
    config.add_route('filtrer_electeurs2', '/api/filtrer_electeurs2')
    config.add_route('verifier_electeur2', '/api/verifier_electeur2')

    # gestion carnet
    config.add_route('gestion_carnet', '/gestion_carnet')
    config.add_route('add_doc_reference', '/api/add_doc_reference')
    config.add_route('ajout_doc_reference', '/api/ajout_doc_reference')
    config.add_route('fokontany_details_api', '/api/fokontany_details')

    # API pour les dropdowns
    config.add_route('districts_api', '/api/districts')
    config.add_route('communes_api', '/api/communes')
    config.add_route('fokontanies_api', '/api/fokontanies')

    # Ajout des routes pour les actions sur les boutons du tableau
    config.add_route('update_remonte', '/api/update_remonte')
    config.add_route('delete_docreference', '/api/delete_docreference')
    config.add_route('delete_dispatchcarnet', '/api/delete_dispatchcarnet')



