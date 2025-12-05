from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import json
import os


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class TalentMaster(db.Model):
    __tablename__ = "talent_master"
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(150), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)

    @staticmethod
    def seed_from_json(filepath='talents.json'):
        """Importe tous les talents depuis le fichier JSON"""
        if not os.path.exists(filepath):
            print(f"❌ Fichier {filepath} introuvable!")
            return 0

        with open(filepath, 'r', encoding='utf-8') as f:
            talents = json.load(f)

        count = 0
        for t in talents:
            if not TalentMaster.query.filter_by(nom=t["nom"]).first():
                db.session.add(TalentMaster(
                    nom=t["nom"],
                    description=t.get("description", "")
                ))
                count += 1

        db.session.commit()
        print(f"✓ {count} talents importés depuis {filepath}")
        return count


class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    creatures = db.relationship("Character",
                                primaryjoin="and_(User.id==Character.user_id, Character.owner_id!=None)",
                                backref="maitre",
                                lazy="dynamic"
                                )

    character = db.relationship('Character', backref='owner', uselist=False, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Character(db.Model):
    __tablename__ = 'characters'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    owner_id = db.Column(db.Integer, db.ForeignKey("characters.id"), nullable=True)  # pour les créatures !
    # Informations de base
    nom = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer)
    sexe = db.Column(db.String(20))
    race = db.Column(db.String(50))
    classe = db.Column(db.String(50), default='Aucune')

    # ========== DONNÉES STATIQUES DES RACES ==========
    RACES_STATS_BASE = {
        'Fée': {
            'force': 2, 'mana': 8, 'rapidite': 10, 'chance': 5,
            'constitution': 1, 'perception': 5, 'intelligence': 9,
            'dexterite': 7, 'charisme': 6, 'ca_base': 33, 'vie_base': 14,
            'de_depart': 6, 'affinite_plus': 'élément choisi', 'affinite_moins': 'opposé choisi'
        },
        'Orc': {
            'force': 9, 'mana': 3, 'rapidite': 3, 'chance': 5,
            'constitution': 10, 'perception': 5, 'intelligence': 2,
            'dexterite': 6, 'charisme': 2, 'ca_base': 22, 'vie_base': 24,
            'de_depart': 8, 'affinite_plus': 'terre', 'affinite_moins': 'vent'
        },
        'Troll': {
            'force': 9, 'mana': 3, 'rapidite': 3, 'chance': 5,
            'constitution': 10, 'perception': 5, 'intelligence': 2,
            'dexterite': 6, 'charisme': 2, 'ca_base': 22, 'vie_base': 24,
            'de_depart': 8, 'affinite_plus': 'terre', 'affinite_moins': 'vent'
        },
        'Demi-géant': {
            'force': 10, 'mana': 3, 'rapidite': 2, 'chance': 5,
            'constitution': 9, 'perception': 4, 'intelligence': 3,
            'dexterite': 3, 'charisme': 6, 'ca_base': 20, 'vie_base': 29,
            'de_depart': 8, 'affinite_plus': 'terre', 'affinite_moins': 'vent'
        },
        'Humain': {
            'force': 4, 'mana': 5, 'rapidite': 5, 'chance': 5,
            'constitution': 5, 'perception': 5, 'intelligence': 7,
            'dexterite': 6, 'charisme': 4, 'ca_base': 26, 'vie_base': 19,
            'de_depart': 8, 'affinite_plus': 'aucun', 'affinite_moins': 'aucun'
        },
        'Semi-elfe': {
            'force': 4, 'mana': 5, 'rapidite': 5, 'chance': 5,
            'constitution': 4, 'perception': 7, 'intelligence': 7,
            'dexterite': 7, 'charisme': 7, 'ca_base': 26, 'vie_base': 19,
            'de_depart': 6, 'affinite_plus': 'aucun', 'affinite_moins': 'aucun'
        },
        'Elfe des bois': {
            'force': 4, 'mana': 6, 'rapidite': 6, 'chance': 5,
            'constitution': 3, 'perception': 8, 'intelligence': 7,
            'dexterite': 8, 'charisme': 10, 'ca_base': 27, 'vie_base': 20,
            'de_depart': 6, 'affinite_plus': 'terre/eau/lumière/vent', 'affinite_moins': 'feu/ténèbre'
        },
        'Elfe de la nuit': {
            'force': 4, 'mana': 6, 'rapidite': 6, 'chance': 5,
            'constitution': 3, 'perception': 10, 'intelligence': 7,
            'dexterite': 8, 'charisme': 7, 'ca_base': 27, 'vie_base': 20,
            'de_depart': 6, 'affinite_plus': 'terre/vent/ténèbre', 'affinite_moins': 'feu/lumière'
        },
        'Nain': {
            'force': 6, 'mana': 3, 'rapidite': 6, 'chance': 8,
            'constitution': 7, 'perception': 6, 'intelligence': 9,
            'dexterite': 4, 'charisme': 4, 'ca_base': 30, 'vie_base': 20,
            'de_depart': 6, 'affinite_plus': 'terre/feu', 'affinite_moins': 'vent'
        },
        'Gnome': {
            'force': 4, 'mana': 3, 'rapidite': 7, 'chance': 10,
            'constitution': 5, 'perception': 6, 'intelligence': 9,
            'dexterite': 6, 'charisme': 4, 'ca_base': 31, 'vie_base': 20,
            'de_depart': 6, 'affinite_plus': 'terre/élec', 'affinite_moins': 'vent'
        },
        'Démon': {
            'force': 9, 'mana': 7, 'rapidite': 3, 'chance': 1,
            'constitution': 7, 'perception': 5, 'intelligence': 10,
            'dexterite': 6, 'charisme': 4, 'ca_base': 25, 'vie_base': 21,
            'de_depart': 6, 'affinite_plus': 'ténèbre', 'affinite_moins': 'lumière'
        }
    }

    # ========== TALENTS RACIAUX (référence TalentMaster) ==========
    RACES_TALENTS = {
        'Fée': ['Discussion spirituelle', 'Résistance élémentaire'],
        'Orc': ['Régénération améliorée', 'Posture imposante'],
        'Troll': ['Régénération améliorée', 'Posture imposante'],
        'Humain': ['Apprentissage accru'],
        'Semi-elfe': [],
        'Elfe des bois': ['Discussion spirituelle', 'Connaissance des plantes'],
        'Elfe de la nuit': ['Nyctalopie', 'Discussion spirituelle'],
        'Nain': ['Minage', 'Connaissance des minéraux', 'Forge'],
        'Gnome': ['Nyctalopie', 'Ingénieur'],
        'Demi-géant': ['Posture imposante'],
        'Démon': ['Apprentissage accru', 'Aura démoniaque']
    }

    # ========== BONUS DES CLASSES ==========
    CLASSES_BONUS = {
        'Mage': {'intelligence': 10, 'description': '+10 Intelligence'},
        'Paladin': {'ca': 5, 'description': '+5 CA'},
        'Prêtre': {'mana': 10, 'description': '+10 Sacré'},
        'Guerrier': {'force': 10, 'description': '+10 Force'},
        'Arc': {'dexterite': 10, 'description': '+10 Dextérité'},
        'Dague': {'dexterite': 10, 'description': '+10 Dextérité'},
        'Combattant': {'constitution': 10, 'description': '+10 Constitution'},
        'Bouclier': {'ca': 5, 'description': '+5 CA'},
        'Aucune': {}
    }

    # Progression
    niveau = db.Column(db.Integer, default=1)
    rang = db.Column(db.String(50), default='Débutant')
    experience = db.Column(db.Integer, default=0)
    points_disponibles = db.Column(db.Integer, default=0)

    # Stats actuelles (vie et mana)
    vie_actuelle = db.Column(db.Integer, default=100)
    mana_actuelle = db.Column(db.Integer, default=50)

    # Caractéristiques de base (stockées)
    force = db.Column(db.Integer, default=10)
    rapidite = db.Column(db.Integer, default=10)
    chance = db.Column(db.Integer, default=10)
    constitution = db.Column(db.Integer, default=10)
    perception = db.Column(db.Integer, default=10)
    intelligence = db.Column(db.Integer, default=10)
    dexterite = db.Column(db.Integer, default=10)
    charisme = db.Column(db.Integer, default=10)
    mana = db.Column(db.Integer, default=10)

    # Classe d'armure de base
    ca_base = db.Column(db.Integer, default=10)

    # Affinités élémentaires
    affinite_plus = db.Column(db.String(100))
    affinite_moins = db.Column(db.String(100))

    # Relations
    talents = db.relationship('Talent', backref='character', lazy=True, cascade='all, delete-orphan')
    competences = db.relationship('Competence', backref='character', lazy=True, cascade='all, delete-orphan')
    inventory = db.relationship("InventoryItem", backref="character", lazy="dynamic")

    # ========== MÉTHODES POUR APPLIQUER LES BONUS DE CLASSE ==========

    def get_classe_bonus(self, stat_name):
        """Retourne le bonus de classe pour une stat donnée"""
        if self.classe and self.classe in self.CLASSES_BONUS:
            return self.CLASSES_BONUS[self.classe].get(stat_name, 0)
        return 0

    @property
    def force_totale(self):
        return self.force + self.get_classe_bonus('force')

    @property
    def intelligence_totale(self):
        return self.intelligence + self.get_classe_bonus('intelligence')

    @property
    def dexterite_totale(self):
        return self.dexterite + self.get_classe_bonus('dexterite')

    @property
    def constitution_totale(self):
        return self.constitution + self.get_classe_bonus('constitution')

    @property
    def mana_totale(self):
        return self.mana + self.get_classe_bonus('mana')

    @property
    def ca(self):
        ca = getattr(self, "ca_base", 0)
        if hasattr(self, "get_classe_bonus"):
            ca += self.get_classe_bonus("ca")
        # Change ici ! (remplace 'inventaire' par le bon nom)
        if hasattr(self, "inventory"):
            for invitem in self.inventory:
                if getattr(invitem, "equipe", False) and hasattr(invitem.item, "bonus_ca"):
                    ca += invitem.item.bonus_ca or 0
        return int(ca)

    @property
    def equipement(self):
        """Retourne tous les objets équipés du perso."""
        return [item for item in self.inventaire if item.equipe]
    # ========== PROPRIÉTÉS CALCULÉES ==========

    @property
    def capacite_max_portee(self):
        # 10 force = +5kg
        base = 10  # base en kg si tu veux, ou 0
        bonus = (self.force // 10) * 5
        return base + bonus

    @property
    def poids_total_inventaire(self):
        return sum(item.poids * item.quantite for item in self.inventaire)
    @property
    def force_bonus_des(self):
        return self.force_totale // 10

    @property
    def force_degats_bonus(self):
        return self.force_totale // 10

    @property
    def force_bonus_toucher(self):
        return min(self.force_totale // 20, 10)

    @property
    def force_bonus_inventaire(self):
        return self.force_totale // 20

    @property
    def intelligence_bonus_des(self):
        return self.intelligence_totale // 10

    @property
    def intelligence_degats_bonus(self):
        return self.intelligence_totale // 10

    @property
    def intelligence_bonus_toucher(self):
        return min(self.intelligence_totale // 20, 10)

    @property
    def dexterite_bonus_des(self):
        return self.dexterite_totale // 10

    @property
    def dexterite_degats_bonus(self):
        return self.dexterite_totale // 10

    @property
    def dexterite_bonus_toucher(self):
        return min(self.dexterite_totale // 20, 10)

    @property
    def mana_bonus_des(self):
        return self.mana_totale // 10

    @property
    def mana_max(self):
        return int(self.mana_totale / 5)

    @property
    def chance_bonus_des(self):
        return self.chance // 10

    @property
    def chance_bonus_loot(self):
        return self.chance // 50

    @property
    def constitution_bonus_des(self):
        return self.constitution_totale // 10

    @property
    def vie_base_race(self):
        if self.race in self.RACES_STATS_BASE:
            return self.RACES_STATS_BASE[self.race]['vie_base']
        return 19

    @property
    def vie_max(self):
        const_totale = self.constitution_totale
        return int(2 * (const_totale / 5) + self.vie_base_race)

    @property
    def perception_bonus_des(self):
        return self.perception // 10

    @property
    def rapidite_bonus_des(self):
        return self.rapidite // 10

    @property
    def initiative(self):
        return int(self.rapidite / 20)

    @property
    def deplacement(self):
        return int(self.rapidite / 20)

    @property
    def charisme_bonus_des(self):
        return self.charisme // 10

    @property
    def charisme_niveau_beaute(self):
        return self.charisme // 50

    # ========== MÉTHODES UTILITAIRES ==========

    def get_talents_raciaux(self):
        """Retourne la liste des talents raciaux depuis TalentMaster"""
        talent_noms = self.RACES_TALENTS.get(self.race, [])
        # Récupère les talents depuis TalentMaster
        return TalentMaster.query.filter(TalentMaster.nom.in_(talent_noms)).all()

    def get_de_depart(self):
        if self.race in self.RACES_STATS_BASE:
            return self.RACES_STATS_BASE[self.race]['de_depart']
        return 6

    def appliquer_stats_raciales(self):
        """Applique les stats de base de la race"""
        if self.race in self.RACES_STATS_BASE:
            stats = self.RACES_STATS_BASE[self.race]
            self.force = stats['force']
            self.intelligence = stats['intelligence']
            self.dexterite = stats['dexterite']
            self.constitution = stats['constitution']
            self.rapidite = stats['rapidite']
            self.chance = stats['chance']
            self.perception = stats['perception']
            self.charisme = stats['charisme']
            self.mana = stats['mana']
            self.ca_base = stats['ca_base']
            self.affinite_plus = stats.get('affinite_plus', '')
            self.affinite_moins = stats.get('affinite_moins', '')
            self.vie_actuelle = self.vie_max
            self.mana_actuelle = self.mana_max

    def ajouter_talents_raciaux(self):
        """Ajoute automatiquement les talents raciaux depuis TalentMaster"""
        talents_master = self.get_talents_raciaux()

        for talent_master in talents_master:
            # Vérifier si le talent n'existe pas déjà
            talent_existe = Talent.query.filter_by(
                character_id=self.id,
                nom=talent_master.nom
            ).first()

            if not talent_existe:
                talent = Talent(
                    character_id=self.id,
                    nom=talent_master.nom,
                    description=talent_master.description,
                    origine='inné',
                    palier_actuel='Intermédiaire'
                )
                db.session.add(talent)
        db.session.commit()

    def ajouter_experience(self, montant=1):
        """Ajoute de l'expérience et gère la montée de niveau"""
        self.experience += montant
        niveau_up = False

        while self.experience >= 10:
            self.experience -= 10
            self.niveau += 1
            self.points_disponibles += 5
            niveau_up = True

            if self.niveau >= 20:
                self.rang = 'Légendaire'
            elif self.niveau >= 15:
                self.rang = 'Maître'
            elif self.niveau >= 10:
                self.rang = 'Expert'
            elif self.niveau >= 5:
                self.rang = 'Intermédiaire'

        db.session.commit()
        return niveau_up

class Race(db.Model):
    __tablename__ = "races"
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), unique=True)
    stats_json = db.Column(db.Text)     # stocke un dict des stats de base
    de_depart = db.Column(db.Integer)
    affinite_plus = db.Column(db.String(100))
    affinite_moins = db.Column(db.String(100))

    def get_stats(self):
        return json.loads(self.stats_json)

    @property
    def talents(self):
        # récupère tous les talents raciaux liés (id_race dans table talents ou mapping)
        return TalentMaster.query.join(RaceTalent, RaceTalent.talent_id == TalentMaster.id)\
                                 .filter(RaceTalent.race_id == self.id).all()
class RaceTalent(db.Model):
    __tablename__ = "race_talents"
    id = db.Column(db.Integer, primary_key=True)
    race_id = db.Column(db.Integer, db.ForeignKey('races.id'))
    talent_id = db.Column(db.Integer, db.ForeignKey('talent_master.id'))

class Classe(db.Model):
    __tablename__ = "classes"
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), unique=True)
    description = db.Column(db.String(150))
    bonus_json = db.Column(db.Text)  # {"intelligence": 10} etc

    def get_bonus(self):
        return json.loads(self.bonus_json)

class Talent(db.Model):
    __tablename__ = 'talents'
    id = db.Column(db.Integer, primary_key=True)
    character_id = db.Column(db.Integer, db.ForeignKey('characters.id'), nullable=False)
    nom = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)

    PALIERS = {
        'Novice': {'exp_requis': 10, 'ordre': 1},
        'Intermédiaire': {'exp_requis': 30, 'ordre': 2},
        'Expert': {'exp_requis': 50, 'ordre': 3},
        'Maîtrisé': {'exp_requis': None, 'ordre': 4}
    }

    palier_actuel = db.Column(db.String(50), default='Novice', nullable=False)
    experience = db.Column(db.Integer, default=0)
    origine = db.Column(db.String(50), default='appris')
    peut_progresser = db.Column(db.Boolean, default=True)
    condition_passage = db.Column(db.String(200))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __init__(self, **kwargs):
        super(Talent, self).__init__(**kwargs)
        if self.origine in ['inné', 'histoire']:
            self.palier_actuel = 'Intermédiaire'

    def get_exp_max(self):
        return self.PALIERS[self.palier_actuel]['exp_requis']

    def get_exp_pour_prochain_palier(self):
        exp_max = self.get_exp_max()
        if exp_max is None:
            return None
        return exp_max - self.experience

    def peut_monter_palier(self):
        exp_max = self.get_exp_max()
        if exp_max is None:
            return False
        return self.experience >= exp_max and self.peut_progresser

    def ajouter_experience(self, montant=1):
        exp_max = self.get_exp_max()
        if exp_max is not None:
            self.experience = min(self.experience + montant, exp_max)

            if self.experience >= exp_max:
                self.peut_progresser = False
                if self.palier_actuel == 'Novice':
                    self.condition_passage = 'Méthode ou Exploit requis'
                elif self.palier_actuel == 'Intermédiaire':
                    self.condition_passage = 'Exploit requis'
                elif self.palier_actuel == 'Expert':
                    self.condition_passage = 'Exploit requis'

        db.session.commit()
        return self.peut_monter_palier()

    def monter_palier(self, valide_par_admin=False):
        if not self.peut_monter_palier() and not valide_par_admin:
            return False

        paliers_ordre = ['Novice', 'Intermédiaire', 'Expert', 'Maîtrisé']
        index_actuel = paliers_ordre.index(self.palier_actuel)

        if index_actuel < len(paliers_ordre) - 1:
            self.palier_actuel = paliers_ordre[index_actuel + 1]
            self.experience = 0
            self.peut_progresser = True
            self.condition_passage = None
            db.session.commit()
            return True

        return False

    def get_pourcentage_progression(self):
        exp_max = self.get_exp_max()
        if exp_max is None:
            return 100
        return int((self.experience / exp_max) * 100)


class Competence(db.Model):
    __tablename__ = "competences"
    id = db.Column(db.Integer, primary_key=True)
    character_id = db.Column(db.Integer, db.ForeignKey("characters.id"), nullable=False)
    nom = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    cout_mana = db.Column(db.Integer, default=0)
    degat_base = db.Column(db.Integer, default=0)
    stat_modif = db.Column(db.String(30)) # force, intelligence, dexterite...
    coeff_stat = db.Column(db.Float, default=1.0) # le x
    diviseur = db.Column(db.Integer, default=1) # le y, si tu veux moduler le calcul


class Item(db.Model):
    __tablename__ = "items"
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    poids = db.Column(db.Float, default=0)
    type_objet = db.Column(db.String(30))  # "autre", "arme", "armure", "bouclier", etc
    bonus_ca = db.Column(db.Integer, default=0)
    bonus_force = db.Column(db.Integer, default=0)
    bonus_dexterite = db.Column(db.Integer, default=0)
    bonus_mana = db.Column(db.Integer, default=0)
    # Ajoute d'autres bonus selon besoin

class InventoryItem(db.Model):
    __tablename__ = "inventoryitems"
    id = db.Column(db.Integer, primary_key=True)
    character_id = db.Column(db.Integer, db.ForeignKey("characters.id"), nullable=False)
    item_id = db.Column(db.Integer, db.ForeignKey("items.id"), nullable=False)
    quantite = db.Column(db.Integer, default=1)
    equipe = db.Column(db.Boolean, default=False)  # True si équipé/utilisé

    item = db.relationship("Item")
