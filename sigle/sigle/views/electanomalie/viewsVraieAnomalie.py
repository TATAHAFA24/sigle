from pyramid.view import view_config
from pyramid.httpexceptions import HTTPFound
from pyramid.response import Response
from sqlalchemy import and_, or_, cast, DateTime
from datetime import datetime
from sqlalchemy.sql import text, bindparam
import io
import pandas as pd
from ...models.models import Electeur, Commune, District, Region, Bv, CV, Fokontany,RadiationElecteur,DocReference
from ...models.db_session import DBSessionManager
from decimal import Decimal
from datetime import datetime
from sqlalchemy.orm.exc import NoResultFound
import json
import logging


@view_config(route_name='vraieanomalie', renderer='templates/vraieanomalie.jinja2')
def viewsVraieAnomalie(request):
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
            request.session.flash('Aucune erreur sélectionnée. Veuillez sélectionner une erreur et essayer à nouveau.', 'alert')
            return HTTPFound(location=request.route_url('vraieanomalie'))

        # Ajout des filtres en fonction de l'erreur sélectionnée
        if selected_error == '0':
            base_query = """
                SELECT IDFELECT, NOMELECT, PRENOMELECT, CINELECT,
                       TO_CHAR(DATEDELIV, 'DD/MM/YYYY') AS DATEDELIV,
                       LIEUDELIV,
                       TO_CHAR(DATENAISS, 'DD/MM/YYYY') AS DATENAISS,
                       NEVERS, LIEUNAISS, NOMMEREELECT, NUM_SERIE_CIN,
                       NUM_FEUILLET, NUM_LIGNE, PROFESSION
                FROM electeur
                WHERE (NOMELECT IS NULL AND PRENOMELECT IS NULL)
                   OR (NOMELECT = '' AND PRENOMELECT = '')
            """
        elif selected_error == '1':
            base_query = """
                SELECT IDFELECT, NOMELECT, PRENOMELECT, CINELECT,
                       TO_CHAR(DATEDELIV, 'DD/MM/YYYY') AS DATEDELIV,
                       LIEUDELIV,
                       TO_CHAR(DATENAISS, 'DD/MM/YYYY') AS DATENAISS,
                       NEVERS, LIEUNAISS, NOMMEREELECT, NUM_SERIE_CIN,
                       NUM_FEUILLET, NUM_LIGNE, PROFESSION
                FROM electeur
                WHERE (NOMMEREELECT IS NULL OR NOMMEREELECT = '')
            """
        elif selected_error == '2':
            base_query = """
                SELECT IDFELECT, NOMELECT, PRENOMELECT, CINELECT,
                       TO_CHAR(DATEDELIV, 'DD/MM/YYYY') AS DATEDELIV,
                       LIEUDELIV,
                       TO_CHAR(DATENAISS, 'DD/MM/YYYY') AS DATENAISS,
                       NEVERS, LIEUNAISS, NOMMEREELECT, NUM_SERIE_CIN,
                       NUM_FEUILLET, NUM_LIGNE, PROFESSION
                FROM electeur
                WHERE (((DATENAISS IS NULL AND NEVERS IS NULL)
                       OR (DATENAISS = '' AND NEVERS = ''))
                       OR (DATENAISS IS NOT NULL AND NEVERS IS NOT NULL))
            """
        elif selected_error == '3':
            base_query = """
                SELECT IDFELECT, NOMELECT, PRENOMELECT, CINELECT,
                       TO_CHAR(DATEDELIV, 'DD/MM/YYYY') AS DATEDELIV,
                       LIEUDELIV,
                       TO_CHAR(DATENAISS, 'DD/MM/YYYY') AS DATENAISS,
                       NEVERS, LIEUNAISS, NOMMEREELECT, NUM_SERIE_CIN,
                       NUM_FEUILLET, NUM_LIGNE
                FROM electeur
                WHERE (LIEUNAISS IS NULL OR LIEUNAISS = '')
            """
        elif selected_error == '4':
            base_query = """
                SELECT IDFELECT, NOMELECT, PRENOMELECT, CINELECT,
                       TO_CHAR(DATEDELIV, 'DD/MM/YYYY') AS DATEDELIV,
                       LIEUDELIV,
                       TO_CHAR(DATENAISS, 'DD/MM/YYYY') AS DATENAISS,
                       NEVERS, LIEUNAISS, NOMMEREELECT, NUM_SERIE_CIN,
                       NUM_FEUILLET, NUM_LIGNE, PROFESSION
                FROM electeur
                WHERE (CINELECT IS NULL OR DATEDELIV IS NULL OR LIEUDELIV IS NULL
                       OR CINELECT = '' OR DATEDELIV = '' OR LIEUDELIV = '')
            """
        elif selected_error == '5':
            base_query = r"""
                SELECT IDFELECT, NOMELECT, PRENOMELECT, CINELECT,
                TO_CHAR(DATEDELIV, 'DD/MM/YYYY') AS DATEDELIV,LIEUDELIV,
                TO_CHAR(DATENAISS, 'DD/MM/YYYY') AS DATENAISS,
                NEVERS, LIEUNAISS, NOMMEREELECT, NUM_SERIE_CIN,
                NUM_FEUILLET, NUM_LIGNE, PROFESSION,ADRESSE
                FROM electeur
                WHERE upper(TRIM(NOMELECT)) LIKE upper(TRIM('%aa%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%hh%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%hj%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%hk%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%hq%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%qh%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%hv%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%vh%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%hw%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%hx%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%xh%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%zh%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%np%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%pn%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%tp%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%kp%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%pk%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%pf%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%fp%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%pm%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%zp%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%pz%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%hz%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%jj%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%zr%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%sf%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%sj%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%js%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%vs%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%db%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%df%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%fd%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%hd%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%dk%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%kd%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%nro%'))
                OR REGEXP_LIKE(NOMELECT, '[$&!_@,?;.§%:/\\*µ£#=+¤°+=]')
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%jg%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%hl%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%ln%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%ml%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%nli%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%nla%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%zl%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%md%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%dn%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%dp%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%pd%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%sd%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%dt%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%td%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%vd%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%zd%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%jk%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%kj%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%qj%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%jq%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%jv%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%vj%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%zj%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%kk%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%tk%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%kt%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%bt%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%tb%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%ht%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%tj%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%jt%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%tv%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%vt%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%zt%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%tz%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%qq%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%qv%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%vq%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%vv%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%ww%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%wx%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%xw%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%xx%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%yy%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%zx%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%xz%'))
                OR upper(TRIM(NOMELECT)) LIKE upper(TRIM('%zz%'))
            """
        elif selected_error == '6':
            base_query = r"""
                SELECT IDFELECT, NOMELECT, PRENOMELECT, CINELECT,
                TO_CHAR(DATEDELIV, 'DD/MM/YYYY') AS DATEDELIV,LIEUDELIV,
                TO_CHAR(DATENAISS, 'DD/MM/YYYY') AS DATENAISS,
                NEVERS, LIEUNAISS, NOMMEREELECT, NUM_SERIE_CIN,
                NUM_FEUILLET, NUM_LIGNE, PROFESSION,ADRESSE
                FROM electeur
                WHERE upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%aa%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%hh%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%hj%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%hk%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%hq%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%qh%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%hv%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%vh%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%hw%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%hx%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%xh%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%np%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%pn%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%tp%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%kp%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%pk%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%pf%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%fp%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%pm%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%zp%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%pz%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%hz%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%jj%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%sf%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%sj%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%js%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%vs%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%db%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%df%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%fd%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%hd%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%dk%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%kd%'))
                OR REGEXP_LIKE(PRENOMELECT, '[$&!_@,?;§%:/\*µ£#=+¤°+=]')
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%nro%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%jg%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%hl%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%ln%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%ml%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%nli%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%nla%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%zl%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%md%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%dp%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%pd%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%sd%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%dt%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%td%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%vd%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%zd%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%jk%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%kj%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%qj%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%jq%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%jv%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%vj%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%zj%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%kk%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%tk%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%kt%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%bt%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%tb%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%ht%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%tj%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%jt%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%tv%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%vt%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%zt%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%tz%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%qq%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%qv%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%vq%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%vv%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%ww%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%wx%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%xw%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%xx%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%yy%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%zx%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%xz%'))
                OR upper(TRIM(PRENOMELECT)) LIKE upper(TRIM('%zz%'))
            """
        elif selected_error == '7':
            base_query = """
                SELECT t.IDFELECT, 
                t.NOMELECT, 
                t.PRENOMELECT, 
                t.CINELECT, 
                TO_CHAR(t.DATEDELIV, 'DD/MM/YYYY') AS DATEDELIV, 
                t.LIEUDELIV, 
                TO_CHAR(t.DATENAISS, 'DD/MM/YYYY') AS DATENAISS, 
                t.NEVERS, 
                t.LIEUNAISS, 
                t.NOMMEREELECT, 
                t.NUM_SERIE_CIN, 
                t.NUM_FEUILLET, 
                t.NUM_LIGNE
                FROM electeur t
                WHERE SUBSTR(t.NOMELECT, 1, INSTR(t.NOMELECT, ' ') - 1) IS NOT NULL 
                AND SUBSTR(t.NOMELECT, INSTR(t.NOMELECT, ' ') + 1) IS NOT NULL 
                AND (t.PRENOMELECT IS NULL OR t.PRENOMELECT = '')
            """
        elif selected_error == '8':
            base_query = """
                SELECT IDFELECT,NOMELECT,PRENOMELECT,CINELECT,
                       TO_CHAR(DATEDELIV, 'DD/MM/YYYY') AS DATEDELIV,LIEUDELIV,
                       TO_CHAR(DATENAISS, 'DD/MM/YYYY') AS DATENAISS,NEVERS,LIEUNAISS,
                       NOMMEREELECT,NUM_SERIE_CIN,NUM_FEUILLET,NUM_LIGNE, PROFESSION
                FROM electeur WHERE (DATEDELIV < DATENAISS OR SUBSTR(TO_CHAR(DATEDELIV, 'DD/MM/YYYY'), 7, 4) < NEVERS)
            """
        elif selected_error == '9':
            base_query = """
                SELECT IDFELECT, NOMELECT, PRENOMELECT, CINELECT,
                       TO_CHAR(DATEDELIV, 'DD/MM/YYYY') AS DATEDELIV,
                       LIEUDELIV,
                       TO_CHAR(DATENAISS, 'DD/MM/YYYY') AS DATENAISS,
                       NEVERS, LIEUNAISS, NOMMEREELECT, NUM_SERIE_CIN,
                       NUM_FEUILLET, NUM_LIGNE
                FROM electeur
                WHERE NUM_FEUILLET IS NULL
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
               SELECT IDFELECT, NOMELECT, PRENOMELECT, CINELECT,
                      TO_CHAR(DATEDELIV, 'DD/MM/YYYY') AS DATEDELIV,LIEUDELIV,
                      TO_CHAR(DATENAISS, 'DD/MM/YYYY') AS DATENAISS,
                      NEVERS, LIEUNAISS, NOMMEREELECT, NUM_SERIE_CIN,
                      NUM_FEUILLET, NUM_LIGNE,PROFESSION
               FROM electeur
               WHERE LIEUNAISS IS NULL 
               OR LIEUDELIV = '' 
               OR REGEXP_LIKE(REPLACE(LIEUDELIV, ' ', ''), '[$&!@?;§%:\*µ£#=+¤°+=]')
            """
        elif selected_error == '12':
            base_query = """
                select IDFELECT,nomelect,prenomelect,CINELECT,
                       TO_CHAR(DATEDELIV,'DD/MM/YYYY') as DATEDELIV,LIEUDELIV,
                       TO_CHAR(DATENAISS,'DD/MM/YYYY') as DATENAISS,NEVERS,LIEUNAISS,
                       NOMMEREELECT,NUM_SERIE_CIN,NUM_FEUILLET,NUM_LIGNE,PROFESSION 
                from electeur where IDFDOCREFERENCE not in (select IDFDOCREFERENCE from DOCREFERENCE)  and ETAT='Addition' order by NUM_LIGNE
            """
        elif selected_error == '13':
            base_query = """
                SELECT IDFELECT, NOMELECT, PRENOMELECT, CINELECT,
                       TO_CHAR(DATEDELIV, 'DD/MM/YYYY') AS DATEDELIV,
                       LIEUDELIV,
                       TO_CHAR(DATENAISS, 'DD/MM/YYYY') AS DATENAISS,
                       NEVERS, LIEUNAISS, NOMMEREELECT, NUM_SERIE_CIN,
                       NUM_FEUILLET, NUM_LIGNE,PROFESSION
                FROM electeur
                WHERE CODE_BV IS NULL
            """
           # params['date_limit'] = date_limit
        elif selected_error == '14':
            date_limit = '2006-07-30'  # Définissez la date limite
            base_query = """
                   SELECT IDFELECT, NOMELECT, PRENOMELECT, CINELECT,
                          TO_CHAR(DATEDELIV, 'DD/MM/YYYY') AS DATEDELIV,
                          LIEUDELIV,
                          TO_CHAR(DATENAISS, 'DD/MM/YYYY') AS DATENAISS,
                          NEVERS, LIEUNAISS, NOMMEREELECT, NUM_SERIE_CIN,
                          NUM_FEUILLET, NUM_LIGNE, PROFESSION
                   FROM electeur
                   WHERE DATENAISS > TO_DATE(:date_limit, 'YYYY-MM-DD')
               """
            params['date_limit'] = date_limit  # Ajoutez le paramètre dans un dictionnaire


        elif selected_error == '15':
            base_query = """
                SELECT IDFELECT, NOMELECT, PRENOMELECT, CINELECT,
                        TO_CHAR(DATEDELIV, 'DD/MM/YYYY') AS DATEDELIV,
                        LIEUDELIV,
                        TO_CHAR(DATENAISS, 'DD/MM/YYYY') AS DATENAISS,
                        NEVERS, LIEUNAISS, NOMMEREELECT, NUM_SERIE_CIN,
                        NUM_FEUILLET, NUM_LIGNE, PROFESSION
                FROM electeur
                WHERE DATENAISS > TO_DATE('2006-07-30', 'YYYY-MM-DD')

            """
            params.clear()
        if base_query:
            try:
                # Exécuter la requête SQL
                if params:
                    result = dbsession.execute(text(base_query), params)
                else:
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
                        df.to_excel(writer, index=False, sheet_name='Anomalies')

                        # Ajouter un en-tête et ajuster la largeur des colonnes
                        workbook = writer.book
                        worksheet = writer.sheets['Anomalies']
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
                                        content_disposition='attachment; filename="anomalies.xlsx"')
                    return response

                # Passer les résultats à la vue
                return {
                    'results': data, #ajout le resultat sur le template
                    'data_count': data_count  # Ajout du nombre de résultats

                }

            except Exception as e:
                print(f"Erreur lors de l'exécution de la requête : {e}")
                request.session.flash('Une erreur est survenue lors de l\'exécution de la requête.', 'alert')
                return HTTPFound(location=request.route_url('vraieanomalie'))

        request.session.flash('Erreur de sélection non reconnue.', 'alert')
        return HTTPFound(location=request.route_url('vraieanomalie'))

    return {}

class CustomJSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        elif isinstance(obj, datetime):
            return obj.isoformat()
        return super(CustomJSONEncoder, self).default(obj)

@view_config(route_name='get_electeur_info', request_method='GET', renderer='json')
def get_electeur_info(request):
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
        ).outerjoin(Fokontany, CV.CODE_FOKONTANY == Fokontany.CODE_FOKONTANY
        ).outerjoin(Commune, Fokontany.CODE_COMMUNE == Commune.CODE_COMMUNE
        ).outerjoin(District, Commune.CODE_DISTRICT == District.code_district
        ).outerjoin(Region, District.code_region == Region.CODE_REGION
        ).filter(Electeur.IDFELECT == idfelect).first()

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
                'NUMDOCREFERENCE': electeur_info.NUMDOCREFERENCE,

            }
            return data

        return {'error': 'Electeur not found'}

    except NoResultFound:
        return {'error': 'No result found'}
    except Exception as e:
        return {'error': str(e)}


logger = logging.getLogger(__name__)

@view_config(route_name='update_electeur_info', request_method='POST', renderer='json')
def update_electeur_info(request):
    try:
        data = request.json_body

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

        # Exemple de mise à jour dans la base de données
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
            session.execute(query, {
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
                'nompereelect':nompereelect,
                'sexe': sexe,
                'nevers': nevers,
                'observation': observation,
                'adresse': adresse
            })

        return {'success': True}

    except Exception as e:
        logger.error('Erreur lors de la mise à jour des données: %s', str(e))
        return {'success': False, 'error': str(e)}