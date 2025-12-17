from pyramid.view import view_config
from pyramid.httpexceptions import HTTPFound
from pyramid.response import Response
from sqlalchemy import and_, or_, cast, DateTime
from sqlalchemy.sql import text, bindparam
import io
import pandas as pd
from ...models.models import Electeur, Commune, District, Region, Bv, CV, Fokontany, User
from ...models.db_session import DBSessionManager
from decimal import Decimal
from datetime import datetime
from sqlalchemy.orm.exc import NoResultFound
import json
import logging
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import joinedload
from sqlalchemy.sql import and_


# Configuration du logger
log = logging.getLogger(__name__)
Session = sessionmaker()

@view_config(route_name='traiteDoublon', renderer='templates/traitementDoublons.jinja2')
def traite_doublon(request):
    results = []
    data_count = 0

    if request.method == 'POST':
        selected_error = request.POST.get('selected_error')
        export_excel = request.POST.get('export_excel') == 'true'
        search_column = request.POST.get('search_column')
        print(f"Erreur sélectionnée : {selected_error}")
        print(f"Export Excel : {export_excel}")
        # Connexion à la base de données
        dbsession = DBSessionManager.get_session()

        # Préparer les filtres de requête
        query_filters = []
        params = {}
        date_limit = None

        if not selected_error:
            request.session.flash('Aucune erreur sélectionnée. Veuillez sélectionner une erreur et essayer à nouveau.',
                                  'alert')
            return HTTPFound(location=request.route_url('traiteDoublon'))

        # Ajout des filtres en fonction de l'erreur sélectionnée
        if selected_error == '0':
            base_query = """
               SELECT Distinct t1.IDFELECT,t1.NUM_LIGNE,t1.CINELECT,t1.NUM_SERIE_CIN,t1.NOMELECT,t1.PRENOMELECT,t1.DATENAISS,TO_CHAR(t1.DATENAISS,'DD/MM/YYYY') as DATENAIS,t1.NEVERS,t1.NOMPEREELECT,t1.NOMMEREELECT,t1.CODE_BV,TO_CHAR(t1.DRECENSEMENT,'DD/MM/YYYY') as DRECENSEMENT,TO_CHAR(t1.DATEMAJ,'DD/MM/YYYY HH24:MI:SS') as DATEMAJ,TO_CHAR(t1.DATESAISIE,'DD/MM/YYYY HH24:MI:SS') as DATESAISIE,t1.TYPE_ELECTEUR FROM electeur t1,electeur t2 WHERE t1.IDFELECT <> t2.IDFELECT AND TRIM(t1.CINELECT) = TRIM(t2.CINELECT) AND TRIM(t1.NOMELECT) <> TRIM(t2.NOMELECT)  order by t1.CINELECT,t1.NUM_SERIE_CIN,TRIM(t1.NOMELECT),TRIM(t1.PRENOMELECT),t1.DATENAISS,t1.NEVERS
            """
        elif selected_error == '1':
            base_query = """
                SELECT DISTINCT t1.IDFELECT,t1.NUM_LIGNE,t1.CINELECT,t1.NUM_SERIE_CIN,t1.NOMELECT,t1.PRENOMELECT,t1.DATENAISS,TO_CHAR(t1.DATENAISS,'DD/MM/YYYY') as DATENAIS,t1.NEVERS,t1.NOMPEREELECT,t1.NOMMEREELECT,t1.CODE_BV,TO_CHAR(t1.DRECENSEMENT,'DD/MM/YYYY') as DRECENSEMENT,TO_CHAR(t1.DATEMAJ,'DD/MM/YYYY HH24:MI:SS') as DATEMAJ,TO_CHAR(t1.DATESAISIE,'DD/MM/YYYY HH24:MI:SS') as DATESAISIE,t1.TYPE_ELECTEUR FROM electeur t1,electeur t2 WHERE t1.IDFELECT <> t2.IDFELECT AND t1.CINELECT = t2.CINELECT AND TRIM(upper(t1.NOMELECT)) = TRIM(upper(t2.NOMELECT)) order by TRIM(t1.NOMELECT),t1.CINELECT
            """
        elif selected_error == '2':
            base_query = """
                SELECT DISTINCT t1.IDFELECT,t1.NUM_LIGNE,t1.CINELECT,t1.NUM_SERIE_CIN,t1.NOMELECT,t1.PRENOMELECT,t1.DATENAISS,TO_CHAR(t1.DATENAISS,'DD/MM/YYYY') as DATENAIS,t1.NEVERS,t1.NOMPEREELECT,t1.NOMMEREELECT,t1.CODE_BV,TO_CHAR(t1.DRECENSEMENT,'DD/MM/YYYY') as DRECENSEMENT,TO_CHAR(t1.DATEMAJ,'DD/MM/YYYY HH24:MI:SS') as DATEMAJ,TO_CHAR(t1.DATESAISIE,'DD/MM/YYYY HH24:MI:SS') as DATESAISIE,t1.TYPE_ELECTEUR FROM electeur t1,electeur t2 WHERE t1.IDFELECT <> t2.IDFELECT AND t1.CINELECT = t2.CINELECT AND (TRIM(upper(t1.PRENOMELECT)) = TRIM(upper(t2.PRENOMELECT)) OR (t1.PRENOMELECT IS NULL AND t2.PRENOMELECT IS NULL) OR (t1.PRENOMELECT='' AND t2.PRENOMELECT='')) order by TRIM(t1.PRENOMELECT),t1.CINELECT
            """
        elif selected_error == '3':
            base_query = """
         SELECT Distinct t1.IDFELECT,t1.NUM_LIGNE,t1.CINELECT,t1.NUM_SERIE_CIN,t1.NOMELECT,t1.PRENOMELECT,t1.DATENAISS,TO_CHAR(t1.DATENAISS,'DD/MM/YYYY') as DATENAIS,t1.NEVERS,t1.NOMPEREELECT,t1.NOMMEREELECT,t1.CODE_BV,TO_CHAR(t1.DRECENSEMENT,'DD/MM/YYYY') as DRECENSEMENT,TO_CHAR(t1.DATEMAJ,'DD/MM/YYYY HH24:MI:SS') as DATEMAJ,TO_CHAR(t1.DATESAISIE,'DD/MM/YYYY HH24:MI:SS') as DATESAISIE,t1.TYPE_ELECTEUR FROM electeur t1,electeur t2 WHERE t1.IDFELECT <> t2.IDFELECT AND t1.CINELECT = t2.CINELECT AND (t1.DATENAISS = t2.DATENAISS OR t1.NEVERS = t2.NEVERS) order by t1.CINELECT,t1.DATENAISS,t1.NEVERS   """
        elif selected_error == '4':
            base_query = """
           SELECT DISTINCT t1.IDFELECT,t1.NUM_LIGNE,t1.CINELECT,t1.NUM_SERIE_CIN,t1.NOMELECT,t1.PRENOMELECT,t1.DATENAISS,TO_CHAR(t1.DATENAISS,'DD/MM/YYYY') as DATENAIS,t1.NEVERS,t1.NOMPEREELECT,t1.NOMMEREELECT,t1.CODE_BV,TO_CHAR(t1.DRECENSEMENT,'DD/MM/YYYY') as DRECENSEMENT,TO_CHAR(t1.DATEMAJ,'DD/MM/YYYY HH24:MI:SS') as DATEMAJ,TO_CHAR(t1.DATESAISIE,'DD/MM/YYYY HH24:MI:SS') as DATESAISIE,t1.TYPE_ELECTEUR FROM electeur t1,electeur t2 WHERE t1.IDFELECT <> t2.IDFELECT AND TRIM(upper(t1.NOMELECT)) = TRIM(upper(t2.NOMELECT)) AND (t1.DATENAISS = t2.DATENAISS OR t1.NEVERS = t2.NEVERS) order by TRIM(t1.NOMELECT),t1.DATENAISS,t1.NEVERS """
        elif selected_error == '5':
            base_query = r"""
                SELECT DISTINCT t1.IDFELECT,t1.NUM_LIGNE,t1.CINELECT,t1.NUM_SERIE_CIN,t1.NOMELECT,t1.PRENOMELECT,t1.DATENAISS,TO_CHAR(t1.DATENAISS,'DD/MM/YYYY') as DATENAIS,t1.NEVERS,t1.NOMPEREELECT,t1.NOMMEREELECT,t1.CODE_BV,TO_CHAR(t1.DRECENSEMENT,'DD/MM/YYYY') as DRECENSEMENT,TO_CHAR(t1.DATEMAJ,'DD/MM/YYYY HH24:MI:SS') as DATEMAJ,TO_CHAR(t1.DATESAISIE,'DD/MM/YYYY HH24:MI:SS') as DATESAISIE,t1.TYPE_ELECTEUR FROM electeur t1,electeur t2 WHERE t1.IDFELECT <> t2.IDFELECT AND (TRIM(upper(t1.PRENOMELECT)) = TRIM(upper(t2.PRENOMELECT))) AND (t1.DATENAISS = t2.DATENAISS OR t1.NEVERS = t2.NEVERS) order by TRIM(t1.PRENOMELECT),t1.DATENAISS,t1.NEVERS
            """
        elif selected_error == '6':
            base_query = r"""
                SELECT distinct t1.IDFELECT,t1.NUM_LIGNE,t1.CINELECT,t1.NUM_SERIE_CIN,t1.NOMELECT,t1.PRENOMELECT,t1.DATENAISS,TO_CHAR(t1.DATENAISS,'DD/MM/YYYY') as DATENAIS,t1.NEVERS,t1.NOMPEREELECT,t1.NOMMEREELECT,t1.CODE_BV,TO_CHAR(t1.DRECENSEMENT,'DD/MM/YYYY') as DRECENSEMENT,TO_CHAR(t1.DATEMAJ,'DD/MM/YYYY HH24:MI:SS') as DATEMAJ,TO_CHAR(t1.DATESAISIE,'DD/MM/YYYY HH24:MI:SS') as DATESAISIE,t1.TYPE_ELECTEUR FROM electeur t1,electeur t2 WHERE t1.IDFELECT <> t2.IDFELECT AND TRIM(upper(t1.NOMELECT)) = TRIM(upper(t2.NOMELECT)) AND (TRIM(upper(t1.PRENOMELECT)) = TRIM(upper(t2.PRENOMELECT)) OR (t1.PRENOMELECT IS NULL AND t2.PRENOMELECT IS NULL) OR (t1.PRENOMELECT='' AND t2.PRENOMELECT='')) AND (TRIM(upper(t1.NOMMEREELECT)) = TRIM(upper(t2.NOMMEREELECT)) OR (t1.NOMMEREELECT IS NULL AND t2.NOMMEREELECT IS NULL) OR (t1.NOMMEREELECT='' AND t2.NOMMEREELECT='')) order by TRIM(t1.NOMELECT),TRIM(t1.PRENOMELECT),t1.NOMMEREELECT
            """
        elif selected_error == '7':
            base_query = """
                SELECT t1.IDFELECT,t1.NUM_LIGNE,t1.CINELECT,t1.NUM_SERIE_CIN,t1.NOMELECT,t1.PRENOMELECT,t1.DATENAISS,TO_CHAR(t1.DATENAISS,'DD/MM/YYYY') as DATENAIS,t1.NEVERS,t1.NOMPEREELECT,t1.NOMMEREELECT,t1.CODE_BV,TO_CHAR(t1.DRECENSEMENT,'DD/MM/YYYY') as DRECENSEMENT,TO_CHAR(t1.DATEMAJ,'DD/MM/YYYY HH24:MI:SS') as DATEMAJ,TO_CHAR(t1.DATESAISIE,'DD/MM/YYYY HH24:MI:SS') as DATESAISIE,t1.TYPE_ELECTEUR FROM electeur t1,electeur t2 WHERE t1.IDFELECT <> t2.IDFELECT AND TRIM(upper(t1.NOMELECT)) = TRIM(upper(t2.NOMELECT)) AND (TRIM(upper(t1.PRENOMELECT)) = TRIM(upper(t2.PRENOMELECT)) OR (t1.PRENOMELECT IS NULL AND t2.PRENOMELECT IS NULL) OR (t1.PRENOMELECT='' AND t2.PRENOMELECT='')) AND ((TRIM(upper(t1.NOMPEREELECT)) like CONCAT(TRIM(upper(t2.NOMPEREELECT)),'%(F)') OR TRIM(upper(t2.NOMPEREELECT)) like CONCAT(TRIM(upper(t1.NOMPEREELECT)),'%(F)') OR TRIM(upper(t1.NOMPEREELECT)) = TRIM(upper(t2.NOMPEREELECT))) OR (t1.NOMPEREELECT IS NULL AND t2.NOMPEREELECT IS NULL) OR (t1.NOMPEREELECT='' AND t2.NOMPEREELECT='')) AND ((TRIM(upper(t1.NOMMEREELECT)) like CONCAT(TRIM(upper(t2.NOMMEREELECT)),'%(F)') OR TRIM(upper(t2.NOMMEREELECT)) like CONCAT(TRIM(upper(t1.NOMMEREELECT)),'%(F)') OR TRIM(upper(t1.NOMMEREELECT)) = TRIM(upper(t2.NOMMEREELECT))) OR (t1.NOMMEREELECT IS NULL AND t2.NOMMEREELECT IS NULL) OR (t1.NOMMEREELECT='' AND t2.NOMMEREELECT='')) order by TRIM(t1.NOMELECT),TRIM(t1.PRENOMELECT),TRIM(t1.NOMPEREELECT),TRIM(t1.NOMMEREELECT)
            """
        elif selected_error == '8':
            base_query = """
                SELECT DISTINCT t1.IDFELECT,t1.NUM_LIGNE,t1.CINELECT,t1.NUM_SERIE_CIN,t1.NOMELECT,t1.PRENOMELECT,t1.DATENAISS,TO_CHAR(t1.DATENAISS,'DD/MM/YYYY') as DATENAIS,t1.NEVERS,t1.NOMPEREELECT,t1.NOMMEREELECT,t1.CODE_BV,TO_CHAR(t1.DRECENSEMENT,'DD/MM/YYYY') as DRECENSEMENT,TO_CHAR(t1.DATEMAJ,'DD/MM/YYYY HH24:MI:SS') as DATEMAJ,TO_CHAR(t1.DATESAISIE,'DD/MM/YYYY HH24:MI:SS') as DATESAISIE,t1.TYPE_ELECTEUR FROM electeur t1,electeur t2 WHERE t1.IDFELECT <> t2.IDFELECT AND TRIM(upper(t1.NOMELECT)) = TRIM(upper(t2.NOMELECT)) AND (TRIM(upper(t1.PRENOMELECT)) = TRIM(upper(t2.PRENOMELECT)) OR (t1.PRENOMELECT IS NULL AND t2.PRENOMELECT IS NULL) OR (t1.PRENOMELECT='' AND t2.PRENOMELECT='')) AND (t1.DATENAISS = t2.DATENAISS OR t1.NEVERS = t2.NEVERS) order by TRIM(t1.NOMELECT),TRIM(t1.PRENOMELECT),t1.DATENAISS,t1.NEVERS"""
        elif selected_error == '9':
            base_query = """
                SELECT Distinct t1.IDFELECT,t1.NUM_LIGNE,t1.CINELECT,t1.NUM_SERIE_CIN,t1.NOMELECT,t1.PRENOMELECT,t1.DATENAISS,TO_CHAR(t1.DATENAISS,'DD/MM/YYYY') as DATENAIS,t1.NEVERS,t1.NOMPEREELECT,t1.NOMMEREELECT,t1.CODE_BV,TO_CHAR(t1.DRECENSEMENT,'DD/MM/YYYY') as DRECENSEMENT,TO_CHAR(t1.DATEMAJ,'DD/MM/YYYY HH24:MI:SS') as DATEMAJ,TO_CHAR(t1.DATESAISIE,'DD/MM/YYYY HH24:MI:SS') as DATESAISIE,t1.TYPE_ELECTEUR FROM electeur t1,electeur t2 WHERE t1.IDFELECT <> t2.IDFELECT AND TRIM(upper(t1.NOMELECT)) = TRIM(upper(t2.NOMELECT)) AND (TRIM(upper(t1.PRENOMELECT)) = TRIM(upper(t2.PRENOMELECT)) OR (t1.PRENOMELECT IS NULL AND t2.PRENOMELECT IS NULL) OR (t1.PRENOMELECT='' AND t2.PRENOMELECT='')) AND (t1.DATENAISS = t2.DATENAISS OR t1.NEVERS = t2.NEVERS) AND ((TRIM(upper(t1.NOMPEREELECT)) like CONCAT(TRIM(upper(t2.NOMPEREELECT)),'%(F)') OR TRIM(upper(t2.NOMPEREELECT)) like CONCAT(TRIM(upper(t1.NOMPEREELECT)),'%(F)') OR TRIM(upper(t1.NOMPEREELECT)) = TRIM(upper(t2.NOMPEREELECT))) OR (t1.NOMPEREELECT IS NULL AND t2.NOMPEREELECT IS NULL) OR (t1.NOMPEREELECT='' AND t2.NOMPEREELECT='')) AND ((TRIM(upper(t1.NOMMEREELECT)) like CONCAT(TRIM(upper(t2.NOMMEREELECT)),'%(F)') OR TRIM(upper(t2.NOMMEREELECT)) like CONCAT(TRIM(upper(t1.NOMMEREELECT)),'%(F)') OR TRIM(upper(t1.NOMMEREELECT)) = TRIM(upper(t2.NOMMEREELECT))) OR (t1.NOMMEREELECT IS NULL AND t2.NOMMEREELECT IS NULL) OR (t1.NOMMEREELECT='' AND t2.NOMMEREELECT='')) order by TRIM(t1.NOMELECT),TRIM(t1.PRENOMELECT),t1.DATENAISS,t1.NEVERS,TRIM(t1.NOMPEREELECT),TRIM(t1.NOMMEREELECT)
            """
        elif selected_error == '10':
            base_query = r"""
                SELECT IDFELECT,nomelect,prenomelect,CINELECT,
                       TO_CHAR(DATEDELIV, 'DD/MM/YYYY') AS DATEDELIV,LIEUDELIV,
                       TO_CHAR(DATENAISS, 'DD/MM/YYYY') AS DATENAISS,NEVERS,LIEUNAISS,
                       NOMMEREELECT,NUM_SERIE_CIN,NUM_FEUILLET,NUM_LIGNE,PROFESSION
                FROM electeur WHERE REGEXP_LIKE(REPLACE(NUM_SERIE_CIN, ' ', ''), 
                '[$&!_@,?;§%:\*µ£#=+¤°+=]')
            """
        elif selected_error == '11':
            base_query = r"""
               WITH D AS (SELECT TRANSLATE(NOMELECT,'͏ ,²&~#''([-+*|`_\/:§^¨@)]°=+}£¤%0123456789','͏') NOMELECT,TRANSLATE(CASE WHEN (PRENOMELECT IS NULL) THEN '҂' ELSE PRENOMELECT END,'͏ ,²&~#''([-+*|`_\/:§^¨@)]°=+}£¤%0123456789','͏') PRENOMELECT,CASE WHEN (DATENAISS IS NULL)THEN TO_NUMBER(NEVERS)ELSE EXTRACT(YEAR FROM DATENAISS) END ANNEENAISS,SEXE,TRANSLATE(NOMMEREELECT,'͏ ,²&~#''([-+*|`_\/:§^¨@)]°=+}£¤%0123456789','͏') NOMMEREELECT,ROW_NUMBER() OVER (ORDER BY TRANSLATE(NOMELECT,'͏ ,²&~#''([-+*|`_\/:§^¨@)]°=+}£¤%0123456789','͏'),TRANSLATE(CASE WHEN (PRENOMELECT IS NULL) THEN '҂' ELSE PRENOMELECT END,'͏ ,²&~#''([-+*|`_\/:§^¨@)]°=+}£¤%0123456789','͏'),CASE WHEN (DATENAISS IS NULL) THEN TO_NUMBER(NEVERS) ELSE EXTRACT(YEAR FROM DATENAISS) END,SEXE,TRANSLATE(NOMMEREELECT,'͏ ,²&~#''([-+*|`_\/:§^¨@)]°=+}£¤%0123456789','͏')) GROUPE FROM SIGLE.ELECTEUR GROUP BY TRANSLATE(NOMELECT,'͏ ,²&~#''([-+*|`_\/:§^¨@)]°=+}£¤%0123456789','͏'),TRANSLATE(CASE WHEN (PRENOMELECT IS NULL) THEN '҂' ELSE PRENOMELECT END,'͏ ,²&~#''([-+*|`_\/:§^¨@)]°=+}£¤%0123456789','͏'),CASE WHEN (DATENAISS IS NULL) THEN TO_NUMBER(NEVERS) ELSE EXTRACT(YEAR FROM DATENAISS) END,SEXE,TRANSLATE(NOMMEREELECT,'͏ ,²&~#''([-+*|`_\/:§^¨@)]°=+}£¤%0123456789','͏') HAVING (COUNT(*) > 1)) SELECT E.IDFELECT,E.NUM_LIGNE,E.CINELECT,E.NUM_SERIE_CIN,E.NOMELECT,E.PRENOMELECT,E.DATENAISS,TO_CHAR(E.DATENAISS,'DD/MM/YYYY') as DATENAIS,E.NEVERS,E.NOMPEREELECT,E.NOMMEREELECT,E.CODE_BV,TO_CHAR(E.DRECENSEMENT,'DD/MM/YYYY') as DRECENSEMENT,TO_CHAR(E.DATEMAJ,'DD/MM/YYYY HH24:MI:SS') as DATEMAJ,TO_CHAR(E.DATESAISIE,'DD/MM/YYYY HH24:MI:SS') as DATESAISIE,E.TYPE_ELECTEUR  FROM SIGLE.ELECTEUR E INNER JOIN D ON (D.NOMELECT = TRANSLATE(E.NOMELECT,'͏ ,²&~#''([-+*|`_\/:§^¨@)]°=+}£¤%0123456789','͏')) AND (D.PRENOMELECT = TRANSLATE(CASE WHEN (E.PRENOMELECT IS NULL) THEN '҂' ELSE E.PRENOMELECT END,'͏ ,²&~#''([-+*|`_\/:§^¨@)]°=+}£¤%0123456789','͏'))AND (D.ANNEENAISS = CASE WHEN (E.DATENAISS IS NULL) THEN TO_NUMBER(E.NEVERS) ELSE EXTRACT(YEAR FROM E.DATENAISS) END) AND (D.SEXE = E.SEXE) AND (D.NOMMEREELECT = TRANSLATE(E.NOMMEREELECT,'͏ ,²&~#''([-+*|`_\/:§^¨@)]°=+}£¤%0123456789','͏' )) INNER JOIN SIGLE.BV  ON (BV.CODE_BV = E.CODE_BV)  INNER JOIN SIGLE.CV  ON (CV.CODE_CV = BV.CODE_CV) INNER JOIN SIGLE.FOKONTANY F ON (F.CODE_FOKONTANY = CV.CODE_FOKONTANY) INNER JOIN SIGLE.COMMUNE CO ON (CO.CODE_COMMUNE = F.CODE_COMMUNE) INNER JOIN SIGLE.DISTRICT D ON (D.CODE_DISTRICT = CO.CODE_DISTRICT) INNER JOIN SIGLE.REGION R ON (R.CODE_REGION = D.CODE_REGION) ORDER BY D.GROUPE"""
        elif selected_error == '12':
            base_query = """
                SELECT distinct t1.IDFELECT,t1.NUM_LIGNE,t1.CINELECT,t1.NUM_SERIE_CIN,t1.NOMELECT,t1.PRENOMELECT,t1.DATENAISS,TO_CHAR(t1.DATENAISS,'DD/MM/YYYY') as DATENAIS,t1.NEVERS,t1.NOMPEREELECT,t1.NOMMEREELECT,t1.CODE_BV,TO_CHAR(t1.DRECENSEMENT,'DD/MM/YYYY') as DRECENSEMENT,TO_CHAR(t1.DATEMAJ,'DD/MM/YYYY HH24:MI:SS') as DATEMAJ,TO_CHAR(t1.DATESAISIE,'DD/MM/YYYY HH24:MI:SS') as DATESAISIE,t1.TYPE_ELECTEUR FROM electeur t1,electeur t2 WHERE t1.IDFELECT <> t2.IDFELECT AND t1.NUM_LIGNE = t2.NUM_LIGNE order by TRIM(t1.NUM_LIGNE)"""

        if base_query:
            try:
                # Exécuter la requête SQL
                result = dbsession.execute(text(base_query))

                # Obtenir les colonnes de la description du curseur
                columns = [desc[0] for desc in result.cursor.description]
                data = [dict(zip(columns, row)) for row in result.fetchall()]

                data_count = len(data)

                if data_count == 0:
                    request.session.flash('Aucun résultat trouvé!', 'alert')

                if export_excel:
                    # Créer un DataFrame et sauvegarder en Excel
                    df = pd.DataFrame(data)
                    output = io.BytesIO()
                    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                        df.to_excel(writer, index=False, sheet_name='Doublons')

                        # Ajouter un en-tête et ajuster la largeur des colonnes
                        workbook = writer.book
                        worksheet = writer.sheets['Doublons']
                        header_format = workbook.add_format(
                            {'bold': True, 'border': 1, 'bg_color': '#FFFF00', 'align': 'center'})
                        for col_num, value in enumerate(df.columns):
                            worksheet.write(0, col_num, value, header_format)
                        for i, col in enumerate(df.columns):
                            max_length = df[col].astype(str).map(len).max()
                            worksheet.set_column(i, i, max_length + 2)

                    output.seek(0)
                    response = Response(body=output.read(),
                                        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                                        content_disposition='attachment; filename="doublons.xlsx"')
                    return response

                # Passer les résultats à la vue
                return {
                    'results': data,  # ajout le resultat sur le template
                    'data_count': data_count  # Ajout du nombre de résultats

                }

            except Exception as e:
                print(f"Erreur lors de l'exécution de la requête : {e}")
                request.session.flash('Une erreur est survenue lors de l\'exécution de la requête.', 'alert')
                return HTTPFound(location=request.route_url('traiteDoublon'))

        request.session.flash('Erreur de sélection non reconnue.', 'alert')
        return HTTPFound(location=request.route_url('traiteDoublon'))

    return {}

class CustomJSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        elif isinstance(obj, datetime):
            return obj.isoformat()
        return super(CustomJSONEncoder, self).default(obj)


# Configurer le logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@view_config(route_name='get_electeur_details', request_method='GET', renderer='json')
def get_electeur_details(request):
    idfelect = request.params.get('idfelect')

    if not idfelect:
        logger.error('Missing idfelect parameter')
        return {'error': 'Missing idfelect parameter'}

    try:
        # Obtenir la session via DBSessionManager
        session = DBSessionManager.get_session()
        logger.info(f'Fetching details for Electeur ID: {idfelect}')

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
            ).outerjoin(Commune,Fokontany.CODE_COMMUNE == Commune.CODE_COMMUNE
            ).outerjoin(District, Commune.CODE_DISTRICT == District.code_district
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

        logger.warning(f'No electeur found for ID: {idfelect}')
        return {'error': 'Electeur not found'}

    except NoResultFound:
        logger.error(f'No result found for Electeur ID: {idfelect}')
        return {'error': 'No result found'}
    except Exception as e:
        logger.exception(f'Error fetching details for Electeur ID: {idfelect}')
        return {'error': str(e)}


logger = logging.getLogger(__name__)


@view_config(route_name='delete_electeur', request_method='DELETE', renderer='json')
def delete_electeur(request):
    # Récupérer l'IDFELECT de l'électeur à supprimer
    idfelect = request.params.get('idfelect')

    if not idfelect:
        return {'error': 'Missing idfelect parameter'}

    try:
        # Convertir l'IDFELECT en entier si nécessaire
        idfelect = int(idfelect)
    except ValueError:
        return {'error': 'Invalid idfelect parameter'}

    try:
        # Ouvrir une session via le DBSessionManager
        session = DBSessionManager.get_session()

        # Récupérer l'électeur à supprimer avec l'IDFELECT unique
        electeur = session.query(Electeur).filter(Electeur.IDFELECT == idfelect).one_or_none()

        if electeur is None:
            return {'error': 'Electeur not found'}

        # Supprimer l'électeur spécifique
        session.delete(electeur)
        session.commit()  # Validation de la transaction

        return {'success': True}

    except SQLAlchemyError as e:
        session.rollback()  # Annulation de la transaction en cas d'erreur
        return {'error': f'Error during deletion: {str(e)}'}

    finally:
        session.close()  # Toujours fermer la session après l'opération
