from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, IntegerField, SelectField, TextAreaField, BooleanField
from wtforms.fields import SelectMultipleField
from wtforms.fields.numeric import FloatField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError, NumberRange
from app.models import User, Character


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Mot de passe', validators=[DataRequired()])


class RegisterForm(FlaskForm):
    username = StringField('Nom d\'utilisateur', validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField('Mot de passe', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirmer le mot de passe',
                                     validators=[DataRequired(), EqualTo('password')])

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Ce nom d\'utilisateur est déjà pris.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Cet email est déjà enregistré.')




class AddCreatureForm(FlaskForm):
    nom = StringField("Nom de la créature", validators=[DataRequired()])
    race = StringField("Race", validators=[DataRequired()])
    niveau = IntegerField("Niveau", validators=[DataRequired(), NumberRange(min=1, max=20)])
    force = IntegerField("Force", validators=[DataRequired()])
    mana = IntegerField("Mana", validators=[DataRequired()])
    rapidite = IntegerField("Rapidité", validators=[DataRequired()])
    chance = IntegerField("Chance", validators=[DataRequired()])
    constitution = IntegerField("Constitution", validators=[DataRequired()])
    perception = IntegerField("Perception", validators=[DataRequired()])
    intelligence = IntegerField("Intelligence", validators=[DataRequired()])
    dexterite = IntegerField("Dextérité", validators=[DataRequired()])
    charisme = IntegerField("Charisme", validators=[DataRequired()])


class CreateCharacterForm(FlaskForm):
    nom = StringField('Nom du personnage', validators=[DataRequired(), Length(max=100)])
    age = IntegerField('Âge', validators=[DataRequired(), NumberRange(min=1, max=999)])
    sexe = SelectField('Sexe', choices=[('Homme', 'Homme'), ('Femme', 'Femme'), ('Autre', 'Autre')])
    race = SelectField('Race', choices=[(r, r) for r in Character.RACES_STATS_BASE.keys()], validators=[DataRequired()])
    classe = SelectField('Classe', choices=[(c, c) for c in Character.CLASSES_BONUS.keys()], validators=[DataRequired()])

from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, BooleanField, SelectField
from wtforms.validators import DataRequired, Length


class EditCharacterForm(FlaskForm):
    nom = StringField('Nom', validators=[DataRequired()])
    age = IntegerField('Âge', validators=[NumberRange(min=1)])
    sexe = SelectField('Sexe', choices=[('Homme', 'Homme'), ('Femme', 'Femme'), ('Autre', 'Autre')])
    race = StringField('Race', validators=[DataRequired()])
    niveau = IntegerField('Niveau', validators=[NumberRange(min=1)])
    rang = StringField('Rang')
    experience = IntegerField('Expérience', validators=[NumberRange(min=0, max=9)])

    vie_max = IntegerField('Vie Max', validators=[NumberRange(min=1)])
    vie_actuelle = IntegerField('Vie Actuelle', validators=[NumberRange(min=0)])
    mana_max = IntegerField('Mana Max', validators=[NumberRange(min=0)])
    mana_actuelle = IntegerField('Mana Actuelle', validators=[NumberRange(min=0)])

    force = IntegerField('Force', validators=[NumberRange(min=1)])
    rapidite = IntegerField('Rapidité', validators=[NumberRange(min=1)])
    chance = IntegerField('Chance', validators=[NumberRange(min=1)])
    constitution = IntegerField('Constitution', validators=[NumberRange(min=1)])
    perception = IntegerField('Perception', validators=[NumberRange(min=1)])
    intelligence = IntegerField('Intelligence', validators=[NumberRange(min=1)])
    dexterite = IntegerField('Dextérité', validators=[NumberRange(min=1)])
    charisme = IntegerField('Charisme', validators=[NumberRange(min=1)])
    ca = IntegerField('CA', validators=[NumberRange(min=1)])

class AddCompetenceForm(FlaskForm):
    nom = StringField('Nom de la compétence', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('Description')
    cout_mana = IntegerField('Coût en mana', default=0)
    degat_base = IntegerField('Dégâts de base', default=0)
    stat_modif = SelectField('Stat modifiante', choices=[
        ('force','Force'), ('intelligence','Intelligence'),
        ('dexterite','Dextérité'), ('constitution','Constitution')], default='force')
    coeff_stat = FloatField('Coefficient stat (x)', default=1.0)
    diviseur = IntegerField('Diviseur (y)', default=1)

class AddItemForm(FlaskForm):
    nom = StringField('Nom de l\'objet', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('Description')
    poids = FloatField('Poids (kg)', default=0)
    type_objet = SelectField('Type d\'objet', choices=[
        ('arme', 'Arme'), ('armure', 'Armure'), ('bouclier', 'Bouclier'),
        ('autre', 'Autre')
    ], default='autre')
    quantite = IntegerField('Quantité', default=1, validators=[NumberRange(min=1)])
    bonus_ca = IntegerField('Bonus CA', default=0)
    bonus_force = IntegerField('Bonus Force', default=0)
    bonus_dexterite = IntegerField('Bonus Dextérité', default=0)

from app.models import TalentMaster

class AddTalentForm(FlaskForm):
    talent_id = SelectField("Talent", coerce=int)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.talent_id.choices = [(t.id, t.nom) for t in TalentMaster.query.order_by(TalentMaster.nom)]

class AddTalentExpForm(FlaskForm):
    montant = IntegerField('Points d\'expérience', validators=[DataRequired(), NumberRange(min=1, max=50)], default=1)






class EditOwnStatsForm(FlaskForm):
    """Formulaire pour que le joueur édite ses propres stats"""
    # Informations de base

    nom = StringField('Nom du personnage', validators=[DataRequired(), Length(max=100)])
    age = IntegerField('Âge', validators=[DataRequired(), NumberRange(min=1, max=9999)])
    sexe = SelectField('Sexe', choices=[('Homme', 'Homme'), ('Femme', 'Femme'), ('Autre', 'Autre')])

    # Stats - Le joueur peut les modifier librement
    force = IntegerField('Force', validators=[DataRequired(), NumberRange(min=1, max=999)])
    rapidite = IntegerField('Rapidité', validators=[DataRequired(), NumberRange(min=1, max=999)])
    chance = IntegerField('Chance', validators=[DataRequired(), NumberRange(min=1, max=999)])
    constitution = IntegerField('Constitution', validators=[DataRequired(), NumberRange(min=1, max=999)])
    perception = IntegerField('Perception', validators=[DataRequired(), NumberRange(min=1, max=999)])
    intelligence = IntegerField('Intelligence', validators=[DataRequired(), NumberRange(min=1, max=999)])
    dexterite = IntegerField('Dextérité', validators=[DataRequired(), NumberRange(min=1, max=999)])
    charisme = IntegerField('Charisme', validators=[DataRequired(), NumberRange(min=1, max=999)])

    # Vie et mana actuelles
    vie_actuelle = IntegerField('Vie actuelle', validators=[DataRequired(), NumberRange(min=0)])
    mana_actuelle = IntegerField('Mana actuelle', validators=[DataRequired(), NumberRange(min=0)])


class AllocatePointsForm(FlaskForm):
    force = IntegerField('Force', validators=[NumberRange(min=0, max=5)], default=0)
    rapidite = IntegerField('Rapidité', validators=[NumberRange(min=0, max=5)], default=0)
    chance = IntegerField('Chance', validators=[NumberRange(min=0, max=5)], default=0)
    constitution = IntegerField('Constitution', validators=[NumberRange(min=0, max=5)], default=0)
    perception = IntegerField('Perception', validators=[NumberRange(min=0, max=5)], default=0)
    intelligence = IntegerField('Intelligence', validators=[NumberRange(min=0, max=5)], default=0)
    dexterite = IntegerField('Dextérité', validators=[NumberRange(min=0, max=5)], default=0)
    charisme = IntegerField('Charisme', validators=[NumberRange(min=0, max=5)], default=0)

    def validate(self, extra_validators=None):
        if not super().validate(extra_validators):
            return False

        total = (self.force.data + self.rapidite.data + self.chance.data +
                 self.constitution.data + self.perception.data + self.intelligence.data +
                 self.dexterite.data + self.charisme.data)

        if total != 5:
            self.force.errors.append('Le total des points doit être exactement 5.')
            return False

        return True
