from sqlalchemy import Column, Integer, String, create_engine, ForeignKey, Date, DateTime, Text, Numeric, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from .db_session import DBSessionManager


Base = declarative_base()
engine = None

class User(Base):
    __tablename__ = 'userinfo'
    NUM_USERINFO = Column(Integer, primary_key=True)
    code_typeuser = Column(Integer, ForeignKey('typeuser.code_typeuser'))
    code_district = Column(Integer, ForeignKey('district.code_district'))
    NOM_USERINFO = Column(String(50))
    prenom_userinfo = Column(String(70))
    mdp_userinfo = Column(String(50))
    LOGIN = Column(String(12))

    typeuser_rel = relationship('TypeUser', back_populates='users')
    district_rel = relationship('District', back_populates='users')
    electeurs = relationship('Electeur', back_populates='userinfo_rel')

class TypeUser(Base):
    __tablename__ = 'typeuser'
    code_typeuser = Column(Integer, primary_key=True)
    libelle_typeuser = Column(String(50))
    users = relationship('User', back_populates='typeuser_rel')

# IDFDOCREFERENCE
class DocReference(Base):
        __tablename__ = 'docreference'

        IDFDOCREFERENCE = Column(String(14), primary_key=True)
        CODE_FOKONTANY = Column(String(8), nullable=True)
        NUMDOCREFERENCE = Column(String(50), nullable=True)
        DATEDOCREFERENCE = Column(DateTime, nullable=True)
        IDFDISPATCH = Column(String(10), nullable=True)
        REMONTE = Column(String(1), nullable=True)

        def __repr__(self):
            return (f"<DocReference(IDFDOCREFERENCE='{self.IDFDOCREFERENCE}', "
                    f"CODE_FOKONTANY='{self.CODE_FOKONTANY}', "
                    f"NUMDOCREFERENCE='{self.NUMDOCREFERENCE}', "
                    f"DATEDOCREFERENCE={self.DATEDOCREFERENCE}, "
                    f"IDFDISPATCH='{self.IDFDISPATCH}', "
                    f"REMONTE='{self.REMONTE}')>")

#COMPUTEUR
class Compteur(Base):
    __tablename__ = 'compteur'

    IDF = Column(Integer, primary_key=True)  # NUMBER
    IDFDOCREFERENCE = Column(String(14), nullable=True)  # CHAR(14 BYTE)
    COMPTEUR = Column(Integer, nullable=True)  # NUMBER

    def __repr__(self):
        return (f"<Computeur(IDF='{self.IDF}', "
                f"IDFDOCREFERENCE='{self.IDFDOCREFERENCE}', "
                f"COMPTEUR='{self.COMPTEUR}')>")

#REGION

class Region(Base):
    __tablename__ = 'region'

    CODE_REGION = Column(String(2), primary_key=True)
    LIBELLE_REGION = Column(String(130), nullable=False)
    LIEU_REGION = Column(String(130), nullable=True)

    def __repr__(self):
        return (f"<Region(CODE_REGION='{self.CODE_REGION}', LIBELLE_REGION='{self.LIBELLE_REGION}', "
                f"LIEU_REGION='{self.LIEU_REGION}')>")


# DISTRICT
class District(Base):
    __tablename__ = 'district'

    code_district = Column(Integer, primary_key=True)
    libelle_district = Column(String(130))
    code_region = Column(String(2), ForeignKey('region.CODE_REGION'))

    region_rel = relationship('Region', back_populates='districts')
    communes = relationship('Commune', back_populates='district_rel')
    users = relationship('User', back_populates='district_rel')

    def __repr__(self):
        return f"<District(code_district='{self.code_district}', libelle_district='{self.libelle_district}')>"


Region.districts = relationship('District', order_by=District.code_district, back_populates='region_rel')


# COMMUNE
class Commune(Base):
    __tablename__ = 'commune'

    CODE_COMMUNE = Column(String(6), primary_key=True)
    CODE_DISTRICT = Column(Integer, ForeignKey('district.code_district'))
    LIBELLE_COMMUNE = Column(String(130))
    MAIRE_COMMUNE = Column(String(130), nullable=True)
    CATEGORIE = Column(String(2), nullable=True)
    CHEF_LIEU = Column(String(3), nullable=True)

    district_rel = relationship('District', back_populates='communes')
    fokontanies = relationship('Fokontany', back_populates='commune_rel')

    def __repr__(self):
        return (f"<Commune(CODE_COMMUNE='{self.CODE_COMMUNE}', "
                f"CODE_DISTRICT='{self.CODE_DISTRICT}', "
                f"LIBELLE_COMMUNE='{self.LIBELLE_COMMUNE}')>")


District.communes = relationship('Commune', order_by=Commune.CODE_COMMUNE, back_populates='district_rel')


# FOKONTANY
class Fokontany(Base):
    __tablename__ = 'fokontany'

    CODE_FOKONTANY = Column(String(8), primary_key=True)
    CODE_COMMUNE = Column(String(6), ForeignKey('commune.CODE_COMMUNE'), nullable=False)
    LIBELLE_FOKONTANY = Column(String(130), nullable=False)
    CHEF_FOKONTANY = Column(String(130), nullable=True)

    commune_rel = relationship('Commune', back_populates='fokontanies')
    cvs = relationship('CV', back_populates='fokontany_rel')

    def __repr__(self):
        return (f"<Fokontany(CODE_FOKONTANY='{self.CODE_FOKONTANY}', "
                f"CODE_COMMUNE='{self.CODE_COMMUNE}', "
                f"LIBELLE_FOKONTANY='{self.LIBELLE_FOKONTANY}', "
                f"CHEF_FOKONTANY='{self.CHEF_FOKONTANY}')>")


Commune.fokontanies = relationship('Fokontany', order_by=Fokontany.CODE_FOKONTANY, back_populates='commune_rel')


# CV
class CV(Base):
    __tablename__ = 'cv'

    CODE_CV = Column(String(10), primary_key=True)
    CODE_FOKONTANY = Column(String(8), ForeignKey('fokontany.CODE_FOKONTANY'), nullable=False)
    LIBELLE_CV = Column(String(130), nullable=False)
    EMPLACEMENT_CV = Column(String(130), nullable=True)

    fokontany_rel = relationship('Fokontany', back_populates='cvs')
    bvs = relationship('Bv', back_populates='cv_rel')

    def __repr__(self):
        return (f"<CV(CODE_CV='{self.CODE_CV}', "
                f"CODE_FOKONTANY='{self.CODE_FOKONTANY}', "
                f"LIBELLE_CV='{self.LIBELLE_CV}', "
                f"EMPLACEMENT_CV='{self.EMPLACEMENT_CV}')>")


Fokontany.cvs = relationship('CV', order_by=CV.CODE_CV, back_populates='fokontany_rel')


# BV
class Bv(Base):
    __tablename__ = 'bv'

    CODE_BV = Column(String(12), primary_key=True)
    CODE_CV = Column(String(10), ForeignKey('cv.CODE_CV'))
    LIBELLE_BV = Column(String(130))
    EMPLACEMENT = Column(String(130), nullable=True)
    ECLATEMENT = Column(String(250), nullable=True)

    cv_rel = relationship('CV', back_populates='bvs')
    electeurs = relationship('Electeur', back_populates='bv_rel')

    def __repr__(self):
        return (f"<Bv(CODE_BV='{self.CODE_BV}', CODE_CV='{self.CODE_CV}', LIBELLE_BV='{self.LIBELLE_BV}')>")


CV.bvs = relationship('Bv', order_by=Bv.CODE_BV, back_populates='cv_rel')


# ELECTEUR
class Electeur(Base):
    __tablename__ = 'electeur'

    IDFELECT = Column(Numeric(38, 0), primary_key=True)
    CODE_BV = Column(String(12), ForeignKey('bv.CODE_BV'))
    NUM_USERINFO = Column(String(10), ForeignKey('userinfo.NUM_USERINFO'))
    IDFDOCREFERENCE = Column(Numeric(38, 0))
    NUMELECT = Column(String(23))
    IDENTIFIANT = Column(String(26))
    NOMELECT = Column(String(130))
    PRENOMELECT = Column(String(130))
    SEXE = Column(String(8))
    DATENAISS = Column(DateTime)
    NEVERS = Column(String(4))
    LIEUNAISS = Column(String(250))
    CINELECT = Column(String(12))
    DATEDELIV = Column(DateTime)
    LIEUDELIV = Column(String(250))
    PROFESSION = Column(String(250))
    ADRESSE = Column(String(250))
    NOMPEREELECT = Column(String(130))
    NOMMEREELECT = Column(String(130))
    DRECENSEMENT = Column(DateTime)
    DATEMAJ = Column(DateTime)
    ETAT = Column(String(250))
    ANCIEN_CODE_BV = Column(String(24))
    OBSERVATION = Column(String(250))
    NUM_FEUILLET = Column(String(20))
    NUM_SERIE_CIN = Column(String(10))
    VALIDATION = Column(String(20))
    MARQUAGE = Column(String(20))
    ECLATEMENT = Column(String(255))
    VERSION = Column(String(10))
    TYPE_ELECTEUR = Column(String(20))
    DATESAISIE = Column(DateTime)
    USERVALIDATION = Column(String(10))
    NUM_LIGNE = Column(String(3))
    IMAGE_PAGE = Column(String(14))
    NUM_USERMAJ = Column(String(10))
    DATEVALIDATION = Column(DateTime)

    bv_rel = relationship('Bv', back_populates='electeurs')
    userinfo_rel = relationship('User', back_populates='electeurs')

    @property
    def NOM_USERINFO(self):
        if self.userinfo_rel:
            return self.userinfo_rel.NOM_USERINFO
        return None

    @property
    def LIBELLE_COMMUNE(self):
        if self.bv_rel and self.bv_rel.cv_rel and self.bv_rel.cv_rel.fokontany_rel and self.bv_rel.cv_rel.fokontany_rel.commune_rel:
            return self.bv_rel.cv_rel.fokontany_rel.commune_rel.LIBELLE_COMMUNE
        return None

    @property
    def libelle_district(self):
        if self.bv_rel and self.bv_rel.cv_rel and self.bv_rel.cv_rel.fokontany_rel and self.bv_rel.cv_rel.fokontany_rel.commune_rel and self.bv_rel.cv_rel.fokontany_rel.commune_rel.district_rel:
            return self.bv_rel.cv_rel.fokontany_rel.commune_rel.district_rel.libelle_district
        return None

    @property
    def LIBELLE_REGION(self):
        if self.bv_rel and self.bv_rel.cv_rel and self.bv_rel.cv_rel.fokontany_rel and self.bv_rel.cv_rel.fokontany_rel.commune_rel and self.bv_rel.cv_rel.fokontany_rel.commune_rel.district_rel and self.bv_rel.cv_rel.fokontany_rel.commune_rel.district_rel.region_rel:
            return self.bv_rel.cv_rel.fokontany_rel.commune_rel.district_rel.region_rel.LIBELLE_REGION
        return None

    def __repr__(self):
        return (f"<Electeur(IDENTIFIANT='{self.IDENTIFIANT}', NOMELECT='{self.NOMELECT}', "
                f"PRENOMELECT='{self.PRENOMELECT}', LIBELLE_COMMUNE='{self.LIBELLE_COMMUNE}', "
                f"libelle_district='{self.libelle_district}', LIBELLE_REGION='{self.LIBELLE_REGION}')>")

#DISPATCH CARNET
class DispatchCarnet(Base):
    __tablename__ = 'dispatch_carnet'

    IDFDISPATCH = Column(String(10), primary_key=True)
    CODE_FOKONTANY = Column(String(8), nullable=True)
    NBR_RECU = Column(Integer, nullable=True)
    NBR_DISPATCH = Column(Integer, nullable=True)
    DATE_DISPATCH = Column(Date, nullable=True)

    def __repr__(self):
        return (f"<DispatchCarnet(IDFDISPATCH='{self.IDFDISPATCH}', "
                f"CODE_FOKONTANY='{self.CODE_FOKONTANY}', "
                f"NBR_RECU={self.NBR_RECU}, "
                f"NBR_DISPATCH={self.NBR_DISPATCH}, "
                f"DATE_DISPATCH={self.DATE_DISPATCH})>")

#HISTORIQUEELECTEUR
class HistoriqueElecteur(Base):
    __tablename__ = 'historiqueelecteur'

    IDFELECT = Column(Integer, primary_key=True)
    CODE_BV = Column(String(12), nullable=True)
    NUM_USERINFO = Column(String(10), nullable=True)
    IDFDOCREFERENCE = Column(Integer, nullable=True)
    NUMELECT = Column(String(23), nullable=True)
    IDENTIFIANT = Column(String(26), nullable=True)
    NOMELECT = Column(String(130), nullable=True)
    PRENOMELECT = Column(String(130), nullable=True)
    SEXE = Column(String(8), nullable=True)
    DATENAISS = Column(DateTime, nullable=True)
    NEVERS = Column(String(4), nullable=True)
    LIEUNAISS = Column(String(250), nullable=True)
    CINELECT = Column(String(12), nullable=True)
    DATEDELIV = Column(DateTime, nullable=True)
    LIEUDELIV = Column(String(250), nullable=True)
    NOMPEREELECT = Column(String(130), nullable=True)
    NOMMEREELECT = Column(String(130), nullable=True)
    PROFESSION = Column(String(250), nullable=True)
    ADRESSE = Column(String(250), nullable=True)
    DRECENSEMENT = Column(DateTime, nullable=True)
    DATEMAJ = Column(DateTime, nullable=True)
    TYPEACTION = Column(String(130), nullable=True)
    ANCIEN_CODE_BV = Column(String(12), nullable=True)
    DATE_ACTION = Column(DateTime, nullable=True)
    DRADIATION = Column(DateTime, nullable=True)
    NUM_SERIE_CIN = Column(String(10), nullable=True)
    NUM_FEUILLET = Column(String(20), nullable=True)
    VALIDATION = Column(String(20), nullable=True)
    DATESAISIE = Column(DateTime, nullable=True)
    NUM_LIGNE = Column(String(3), nullable=True)
    IMAGE_PAGE = Column(String(14), nullable=True)
    OBSERVATION = Column(String(250), nullable=True)

    def __repr__(self):
        return (f"<HistoriqueElecteur(IDFELECT={self.IDFELECT}, "
                f"CODE_BV='{self.CODE_BV}', "
                f"NUM_USERINFO='{self.NUM_USERINFO}', "
                f"IDFDOCREFERENCE={self.IDFDOCREFERENCE}, "
                f"NUMELECT='{self.NUMELECT}', "
                f"IDENTIFIANT='{self.IDENTIFIANT}', "
                f"NOMELECT='{self.NOMELECT}', "
                f"PRENOMELECT='{self.PRENOMELECT}', "
                f"SEXE='{self.SEXE}', "
                f"DATENAISS={self.DATENAISS}, "
                f"NEVERS='{self.NEVERS}', "
                f"LIEUNAISS='{self.LIEUNAISS}', "
                f"CINELECT='{self.CINELECT}', "
                f"DATEDELIV={self.DATEDELIV}, "
                f"LIEUDELIV='{self.LIEUDELIV}', "
                f"NOMPEREELECT='{self.NOMPEREELECT}', "
                f"NOMMEREELECT='{self.NOMMEREELECT}', "
                f"PROFESSION='{self.PROFESSION}', "
                f"ADRESSE='{self.ADRESSE}', "
                f"DRECENSEMENT={self.DRECENSEMENT}, "
                f"DATEMAJ={self.DATEMAJ}, "
                f"TYPEACTION='{self.TYPEACTION}', "
                f"ANCIEN_CODE_BV='{self.ANCIEN_CODE_BV}', "
                f"DATE_ACTION={self.DATE_ACTION}, "
                f"DRADIATION={self.DRADIATION}, "
                f"NUM_SERIE_CIN='{self.NUM_SERIE_CIN}', "
                f"NUM_FEUILLET='{self.NUM_FEUILLET}', "
                f"VALIDATION='{self.VALIDATION}', "
                f"DATESAISIE={self.DATESAISIE}, "
                f"NUM_LIGNE='{self.NUM_LIGNE}', "
                f"IMAGE_PAGE='{self.IMAGE_PAGE}', "
                f"OBSERVATION='{self.OBSERVATION}')>")

#DOUBLONELECTEUR
class DoubleElecteur(Base):
    __tablename__ = 'doublonelecteur'

    IDFELECT = Column(Integer, primary_key=True)
    CODE_BV = Column(String(12), nullable=True)
    NUM_USERINFO = Column(String(10), nullable=True)
    IDFDOCREFERENCE = Column(Integer, nullable=True)
    NUMELECT = Column(String(23), nullable=True)
    IDENTIFIANT = Column(String(26), nullable=True)
    NOMELECT = Column(String(130), nullable=True)
    PRENOMELECT = Column(String(130), nullable=True)
    SEXE = Column(String(8), nullable=True)
    DATENAISS = Column(DateTime, nullable=True)
    NEVERS = Column(String(4), nullable=True)
    LIEUNAISS = Column(String(250), nullable=True)
    CINELECT = Column(String(12), nullable=True)
    DATEDELIV = Column(DateTime, nullable=True)
    LIEUDELIV = Column(String(250), nullable=True)
    PROFESSION = Column(String(250), nullable=True)
    ADRESSE = Column(String(250), nullable=True)
    NOMPEREELECT = Column(String(130), nullable=True)
    NOMMEREELECT = Column(String(130), nullable=True)
    DRECENSEMENT = Column(DateTime, nullable=True)
    DATEMAJ = Column(DateTime, nullable=True)
    ETAT = Column(String(250), nullable=True)
    OBSERVATION = Column(String(250), nullable=True)
    NUM_FEUILLET = Column(String(20), nullable=True)
    NUM_SERIE_CIN = Column(String(10), nullable=True)
    VERSION = Column(String(10), nullable=True)
    DATESAISIE = Column(DateTime, nullable=True)
    NUM_LIGNE = Column(String(3), nullable=True)
    IMAGE_PAGE = Column(String(14), nullable=True)

    def __repr__(self):
        return (f"<DoubleElecteur(IDFELECT={self.IDFELECT}, "
                f"CODE_BV='{self.CODE_BV}', "
                f"NUM_USERINFO='{self.NUM_USERINFO}', "
                f"IDFDOCREFERENCE={self.IDFDOCREFERENCE}, "
                f"NUMELECT='{self.NUMELECT}', "
                f"IDENTIFIANT='{self.IDENTIFIANT}', "
                f"NOMELECT='{self.NOMELECT}', "
                f"PRENOMELECT='{self.PRENOMELECT}', "
                f"SEXE='{self.SEXE}', "
                f"DATENAISS={self.DATENAISS}, "
                f"NEVERS='{self.NEVERS}', "
                f"LIEUNAISS='{self.LIEUNAISS}', "
                f"CINELECT='{self.CINELECT}', "
                f"DATEDELIV={self.DATEDELIV}, "
                f"LIEUDELIV='{self.LIEUDELIV}', "
                f"PROFESSION='{self.PROFESSION}', "
                f"ADRESSE='{self.ADRESSE}', "
                f"NOMPEREELECT='{self.NOMPEREELECT}', "
                f"NOMMEREELECT='{self.NOMMEREELECT}', "
                f"DRECENSEMENT={self.DRECENSEMENT}, "
                f"DATEMAJ={self.DATEMAJ}, "
                f"ETAT='{self.ETAT}', "
                f"OBSERVATION='{self.OBSERVATION}', "
                f"NUM_FEUILLET='{self.NUM_FEUILLET}', "
                f"NUM_SERIE_CIN='{self.NUM_SERIE_CIN}', "
                f"VERSION='{self.VERSION}', "
                f"DATESAISIE={self.DATESAISIE}, "
                f"NUM_LIGNE='{self.NUM_LIGNE}', "
                f"IMAGE_PAGE='{self.IMAGE_PAGE}')>")


#AVOIRDROIT
class Avoirdroit(Base):
    __tablename__ = 'avoirdroit'

    CODE_TYPEUSER = Column(Integer, primary_key=True)
    NUM_PAGE = Column(Integer)

    def __repr__(self):
        return f"<Avoirdroit(CODE_TYPEUSER='{self.CODE_TYPEUSER}', NUM_PAGE='{self.NUM_PAGE}')>"


#ANOMALIE ELECTEUR
class Anomalieelecteur(Base):
        __tablename__ = 'anomalieelecteur'

        IDFELECT = Column(Integer, primary_key=True)
        CODE_BV = Column(String(12))
        NUM_USERINFO = Column(String(10))
        IDFDOCREFERENCE = Column(Integer)
        NUMELECT = Column(String(23))
        IDENTIFIANT = Column(String(26))
        NOMELECT = Column(String(130))
        PRENOMELECT = Column(String(130))
        SEXE = Column(String(8))
        DATENAISS = Column(DateTime)
        NEVERS = Column(String(4))
        LIEUNAISS = Column(String(250))
        CINELECT = Column(String(12))
        DATEDELIV = Column(DateTime)
        LIEUDELIV = Column(String(250))
        PROFESSION = Column(String(250))
        ADRESSE = Column(String(250))
        NOMPEREELECT = Column(String(130))
        NOMMEREELECT = Column(String(130))
        DRECENSEMENT = Column(DateTime)
        DATEMAJ = Column(DateTime)
        ETAT = Column(String(250))
        OBSERVATION = Column(String(250))
        NUM_FEUILLET = Column(String(20))
        NUM_SERIE_CIN = Column(String(10))
        VERSION = Column(String(10))
        DATESAISIE = Column(DateTime)
        NUM_LIGNE = Column(String(3))
        IMAGE_PAGE = Column(String(14))


#ELECTEUR

#RADIATIONELECTEUR
class RadiationElecteur(Base):
    __tablename__ = 'radiationelecteur'

    IDFELECT = Column(Integer, primary_key=True)
    CODE_BV = Column(String(12), nullable=True)
    NUM_USERINFO = Column(String(100), nullable=True)
    IDFDOCREFERENCE = Column(String(100), nullable=True)
    NUMELECT = Column(String(100), nullable=True)
    IDENTIFIANT = Column(String(26), nullable=True)
    NOMELECT = Column(String(130), nullable=True)
    PRENOMELECT = Column(String(130), nullable=True)
    SEXE = Column(String(8), nullable=True)
    DATENAISS = Column(DateTime, nullable=True)
    NEVERS = Column(String(100), nullable=True)
    LIEUNAISS = Column(String(250), nullable=True)
    CINELECT = Column(String(100), nullable=True)
    DATEDELIV = Column(DateTime, nullable=True)
    LIEUDELIV = Column(String(250), nullable=True)
    NOMPEREELECT = Column(String(130), nullable=True)
    NOMMEREELECT = Column(String(130), nullable=True)
    PROFESSION = Column(String(250), nullable=True)
    ADRESSE = Column(String(250), nullable=True)
    DRECENSEMENT = Column(DateTime, nullable=True)
    DATEMAJ = Column(DateTime, nullable=True)
    ETAT = Column(String(250), nullable=True)
    CODE_BV_ACT = Column(String(20), nullable=True)
    OBSERVATION = Column(String(250), nullable=True)
    DRADIATION = Column(DateTime, nullable=True)
    NUM_CARNET = Column(String(100), nullable=True)
    NUM_FEUILLET = Column(String(100), nullable=True)
    NUM_SERIE_CIN = Column(String(12), nullable=True)
    DATESAISIE = Column(DateTime, nullable=True)
    NUM_LIGNE = Column(String(3), nullable=True)
    IMAGE_PAGE = Column(String(14), nullable=True)

    def __repr__(self):
        return (f"<RadiationElecteur(IDFELECT={self.IDFELECT}, CODE_BV='{self.CODE_BV}', "
                f"NUM_USERINFO='{self.NUM_USERINFO}', IDFDOCREFERENCE='{self.IDFDOCREFERENCE}', "
                f"NUMELECT='{self.NUMELECT}', IDENTIFIANT='{self.IDENTIFIANT}', "
                f"NOMELECT='{self.NOMELECT}', PRENOMELECT='{self.PRENOMELECT}', "
                f"SEXE='{self.SEXE}', DATENAISS={self.DATENAISS}, NEVERS='{self.NEVERS}', "
                f"LIEUNAISS='{self.LIEUNAISS}', CINELECT='{self.CINELECT}', "
                f"DATEDELIV={self.DATEDELIV}, LIEUDELIV='{self.LIEUDELIV}', "
                f"NOMPEREELECT='{self.NOMPEREELECT}', NOMMEREELECT='{self.NOMMEREELECT}', "
                f"PROFESSION='{self.PROFESSION}', ADRESSE='{self.ADRESSE}', "
                f"DRECENSEMENT={self.DRECENSEMENT}, DATEMAJ={self.DATEMAJ}, "
                f"ETAT='{self.ETAT}', CODE_BV_ACT='{self.CODE_BV_ACT}', "
                f"OBSERVATION='{self.OBSERVATION}', DRADIATION={self.DRADIATION}, "
                f"NUM_CARNET='{self.NUM_CARNET}', NUM_FEUILLET='{self.NUM_FEUILLET}', "
                f"NUM_SERIE_CIN='{self.NUM_SERIE_CIN}', DATESAISIE={self.DATESAISIE}, "
                f"NUM_LIGNE='{self.NUM_LIGNE}', IMAGE_PAGE='{self.IMAGE_PAGE}')>")

#ELECTEUR TEMP
class ElecteurTemp(Base):
    __tablename__ = 'electeurtemp'

    IDFELECT = Column(Integer, primary_key=True)
    CODE_BV = Column(String(12), nullable=True)
    NUM_USERINFO = Column(String(10), nullable=True)
    IDFDOCREFERENCE = Column(Integer, nullable=True)
    NUMELECT = Column(String(23), nullable=True)
    IDENTIFIANT = Column(String(26), nullable=True)
    NOMELECT = Column(String(130), nullable=True)
    PRENOMELECT = Column(String(130), nullable=True)
    SEXE = Column(String(8), nullable=True)
    DATENAISS = Column(DateTime, nullable=True)
    NEVERS = Column(String(4), nullable=True)
    LIEUNAISS = Column(String(250), nullable=True)
    CINELECT = Column(String(12), nullable=True)
    DATEDELIV = Column(DateTime, nullable=True)
    LIEUDELIV = Column(String(250), nullable=True)
    PROFESSION = Column(String(250), nullable=True)
    ADRESSE = Column(String(250), nullable=True)
    NOMPEREELECT = Column(String(130), nullable=True)
    NOMMEREELECT = Column(String(130), nullable=True)
    DRECENSEMENT = Column(DateTime, nullable=True)
    DATEMAJ = Column(DateTime, nullable=True)
    ETAT = Column(String(250), nullable=True)
    ANCIEN_CODE_BV = Column(String(24), nullable=True)
    OBSERVATION = Column(String(250), nullable=True)
    NUM_FEUILLET = Column(String(20), nullable=True)
    NUM_SERIE_CIN = Column(String(10), nullable=True)
    VALIDATION = Column(String(20), nullable=True)
    MARQUAGE = Column(String(20), nullable=True)
    ECLATEMENT = Column(String(255), nullable=True)
    VERSION = Column(String(10), nullable=True)
    TYPE_ELECTEUR = Column(String(20), nullable=True)
    DATESAISIE = Column(DateTime, nullable=True)
    USERVALIDATION = Column(String(10), nullable=True)
    NUM_LIGNE = Column(String(3), nullable=True)
    IMAGE_PAGE = Column(String(14), nullable=True)
    AUTORIZ = Column(Numeric(1, 0), nullable=True)

    def __repr__(self):
        return (f"<ElecteurTemp(IDFELECT={self.IDFELECT}, "
                f"CODE_BV='{self.CODE_BV}', "
                f"NUM_USERINFO='{self.NUM_USERINFO}', "
                f"IDFDOCREFERENCE={self.IDFDOCREFERENCE}, "
                f"NUMELECT='{self.NUMELECT}', "
                f"IDENTIFIANT='{self.IDENTIFIANT}', "
                f"NOMELECT='{self.NOMELECT}', "
                f"PRENOMELECT='{self.PRENOMELECT}', "
                f"SEXE='{self.SEXE}', "
                f"DATENAISS={self.DATENAISS}, "
                f"NEVERS='{self.NEVERS}', "
                f"LIEUNAISS='{self.LIEUNAISS}', "
                f"CINELECT='{self.CINELECT}', "
                f"DATEDELIV={self.DATEDELIV}, "
                f"LIEUDELIV='{self.LIEUDELIV}', "
                f"PROFESSION='{self.PROFESSION}', "
                f"ADRESSE='{self.ADRESSE}', "
                f"NOMPEREELECT='{self.NOMPEREELECT}', "
                f"NOMMEREELECT='{self.NOMMEREELECT}', "
                f"DRECENSEMENT={self.DRECENSEMENT}, "
                f"DATEMAJ={self.DATEMAJ}, "
                f"ETAT='{self.ETAT}', "
                f"ANCIEN_CODE_BV='{self.ANCIEN_CODE_BV}', "
                f"OBSERVATION='{self.OBSERVATION}', "
                f"NUM_FEUILLET='{self.NUM_FEUILLET}', "
                f"NUM_SERIE_CIN='{self.NUM_SERIE_CIN}', "
                f"VALIDATION='{self.VALIDATION}', "
                f"MARQUAGE='{self.MARQUAGE}', "
                f"ECLATEMENT='{self.ECLATEMENT}', "
                f"VERSION='{self.VERSION}', "
                f"TYPE_ELECTEUR='{self.TYPE_ELECTEUR}', "
                f"DATESAISIE={self.DATESAISIE}, "
                f"USERVALIDATION='{self.USERVALIDATION}', "
                f"NUM_LIGNE='{self.NUM_LIGNE}', "
                f"IMAGE_PAGE='{self.IMAGE_PAGE}', "
                f"AUTORIZ={self.AUTORIZ})>")



#CORRECTION ELECTEUR
class CorrectionElect(Base):
    __tablename__ = 'correctionelect'

    # Définir une ou plusieurs colonnes comme clé primaire
    IDFELECT = Column(Numeric(38, 0), primary_key=True)
    CODE_BV = Column(String(12), nullable=True)
    NUM_USERINFO = Column(String(10), nullable=True)
    IDFDOCREFERENCE = Column(Numeric(38, 0), nullable=True)
    NUMELECT = Column(String(23), nullable=True)
    IDENTIFIANT = Column(String(26), nullable=True)
    NOMELECT = Column(String(130), nullable=True)
    PRENOMELECT = Column(String(130), nullable=True)
    SEXE = Column(String(8), nullable=True)
    DATENAISS = Column(DateTime, nullable=True)
    NEVERS = Column(String(4), nullable=True)
    LIEUNAISS = Column(String(250), nullable=True)
    CINELECT = Column(String(12), nullable=True)
    DATEDELIV = Column(DateTime, nullable=True)
    LIEUDELIV = Column(String(250), nullable=True)
    PROFESSION = Column(String(250), nullable=True)
    ADRESSE = Column(String(250), nullable=True)
    NOMPEREELECT = Column(String(130), nullable=True)
    NOMMEREELECT = Column(String(130), nullable=True)
    DRECENSEMENT = Column(DateTime, nullable=True)
    DATEMAJ = Column(DateTime, nullable=True)
    ETAT = Column(String(250), nullable=True)
    ANCIEN_CODE_BV = Column(String(12), nullable=True)
    OBSERVATION = Column(String(250), nullable=True)
    COMPTER = Column(Numeric, nullable=True)
    NUM_FEUILLET = Column(String(20), nullable=True)
    NUM_SERIE_CIN = Column(String(10), nullable=True)
    VALIDATION = Column(String(20), nullable=True)
    DATESAISIE = Column(DateTime, nullable=True)
    TYPE_CORRECTION = Column(String(250), nullable=True)
    NUM_LIGNE = Column(String(3), nullable=True)
    IMAGE_PAGE = Column(String(14), nullable=True)

    def __repr__(self):
        return (f"<CorrectionElect(IDFELECT={self.IDFELECT}, CODE_BV='{self.CODE_BV}', "
                f"NUM_USERINFO='{self.NUM_USERINFO}', IDFDOCREFERENCE={self.IDFDOCREFERENCE}, "
                f"NUMELECT='{self.NUMELECT}', IDENTIFIANT='{self.IDENTIFIANT}', "
                f"NOMELECT='{self.NOMELECT}', PRENOMELECT='{self.PRENOMELECT}', "
                f"SEXE='{self.SEXE}', DATENAISS={self.DATENAISS}, NEVERS='{self.NEVERS}', "
                f"LIEUNAISS='{self.LIEUNAISS}', CINELECT='{self.CINELECT}', "
                f"DATEDELIV={self.DATEDELIV}, LIEUDELIV='{self.LIEUDELIV}', "
                f"PROFESSION='{self.PROFESSION}', ADRESSE='{self.ADRESSE}', "
                f"NOMPEREELECT='{self.NOMPEREELECT}', NOMMEREELECT='{self.NOMMEREELECT}', "
                f"DRECENSEMENT={self.DRECENSEMENT}, DATEMAJ={self.DATEMAJ}, "
                f"ETAT='{self.ETAT}', ANCIEN_CODE_BV='{self.ANCIEN_CODE_BV}', "
                f"OBSERVATION='{self.OBSERVATION}', COMPTER={self.COMPTER}, "
                f"NUM_FEUILLET='{self.NUM_FEUILLET}', NUM_SERIE_CIN='{self.NUM_SERIE_CIN}', "
                f"VALIDATION='{self.VALIDATION}', DATESAISIE={self.DATESAISIE}, "
                f"TYPE_CORRECTION='{self.TYPE_CORRECTION}', NUM_LIGNE='{self.NUM_LIGNE}', "
                f"IMAGE_PAGE='{self.IMAGE_PAGE}')>")


#NOM PAGES
class NomPages(Base):
    __tablename__ = 'nompages'

    NUM_PAGE = Column(Integer, primary_key=True)
    NOM_PAGE = Column(String(250), nullable=True)

    def __repr__(self):
        return (f"<NomPages(NUM_PAGE={self.NUM_PAGE}, "
                f"NOM_PAGE='{self.NOM_PAGE}')>")

def init_model(engine_url):
    global engine
    engine = create_engine(engine_url)
    Base.metadata.create_all(engine)
    DBSessionManager.initialize(engine)
    print("DBSessionManager initialisé :", DBSessionManager._session_factory)


