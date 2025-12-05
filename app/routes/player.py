from random import randint
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User, Character, Talent, TalentMaster, Race, Classe, Item, InventoryItem, Competence
from app.forms import LoginForm, RegisterForm, CreateCharacterForm, AllocatePointsForm, EditOwnStatsForm, AddTalentForm, \
    AddItemForm, AddCompetenceForm, AddCreatureForm

player_bp = Blueprint('player', __name__)

RACES_STATS_BASE = {
    'Fée': {'force': 2, 'mana': 8, 'rapidite': 10, 'chance': 5, 'constitution': 1, 'perception': 5, 'intelligence': 9, 'dexterite': 7, 'charisme': 6, 'ca_base': 33, 'vie_base': 14, 'de_depart': 6},
    'Orc': {'force': 9, 'mana': 3, 'rapidite': 3, 'chance': 5, 'constitution': 10, 'perception': 5, 'intelligence': 2, 'dexterite': 6, 'charisme': 2, 'ca_base': 22, 'vie_base': 24, 'de_depart': 8},
    'Troll': {'force': 9, 'mana': 3, 'rapidite': 3, 'chance': 5, 'constitution': 10, 'perception': 5, 'intelligence': 2, 'dexterite': 6, 'charisme': 2, 'ca_base': 22, 'vie_base': 24, 'de_depart': 8},
    'Demi-géant': {'force': 10, 'mana': 3, 'rapidite': 2, 'chance': 5, 'constitution': 9, 'perception': 4, 'intelligence': 3, 'dexterite': 3, 'charisme': 6, 'ca_base': 20, 'vie_base': 29, 'de_depart': 8},
    'Humain': {'force': 4, 'mana': 5, 'rapidite': 5, 'chance': 5, 'constitution': 5, 'perception': 5, 'intelligence': 7, 'dexterite': 6, 'charisme': 4, 'ca_base': 26, 'vie_base': 19, 'de_depart': 8},
    'Semi-elfe': {'force': 4, 'mana': 5, 'rapidite': 5, 'chance': 5, 'constitution': 4, 'perception': 7, 'intelligence': 7, 'dexterite': 7, 'charisme': 7, 'ca_base': 26, 'vie_base': 19, 'de_depart': 6},
    'Elfe des bois': {'force': 4, 'mana': 6, 'rapidite': 6, 'chance': 5, 'constitution': 3, 'perception': 8, 'intelligence': 7, 'dexterite': 8, 'charisme': 10, 'ca_base': 27, 'vie_base': 20, 'de_depart': 6},
    'Elfe de la nuit': {'force': 4, 'mana': 6, 'rapidite': 6, 'chance': 5, 'constitution': 3, 'perception': 10, 'intelligence': 7, 'dexterite': 8, 'charisme': 7, 'ca_base': 27, 'vie_base': 20, 'de_depart': 6},
    'Nain': {'force': 6, 'mana': 3, 'rapidite': 6, 'chance': 8, 'constitution': 7, 'perception': 6, 'intelligence': 9, 'dexterite': 4, 'charisme': 4, 'ca_base': 30, 'vie_base': 20, 'de_depart': 6},
    'Gnome': {'force': 4, 'mana': 3, 'rapidite': 7, 'chance': 10, 'constitution': 5, 'perception': 6, 'intelligence': 9, 'dexterite': 6, 'charisme': 4, 'ca_base': 31, 'vie_base': 20, 'de_depart': 6},
    'Démon': {'force': 9, 'mana': 7, 'rapidite': 3, 'chance': 1, 'constitution': 7, 'perception': 5, 'intelligence': 10, 'dexterite': 6, 'charisme': 4, 'ca_base': 25, 'vie_base': 21, 'de_depart': 6}
}



@player_bp.route('/')
def index():
    return render_template('base.html')


@player_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('player.character_sheet'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            next_page = request.args.get('next')
            flash('Connexion réussie!', 'success')
            if user.is_admin:
                return redirect(url_for('admin.dashboard'))
            return redirect(next_page) if next_page else redirect(url_for('player.character_sheet'))
        else:
            flash('Email ou mot de passe incorrect.', 'danger')

    return render_template('login.html', form=form)


@player_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('player.character_sheet'))

    form = RegisterForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        flash('Compte créé avec succès! Créez maintenant votre personnage.', 'success')
        login_user(user)
        return redirect(url_for('player.create_character'))

    return render_template('register.html', form=form)


@player_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Déconnexion réussie.', 'info')
    return redirect(url_for('player.login'))

@player_bp.route('/inventory/add', methods=['GET', 'POST'])
@login_required
def add_item():
    form = AddItemForm()
    if form.validate_on_submit():
        item = Item(
            nom=form.nom.data,
            description=form.description.data,
            poids=form.poids.data,
            type_objet=form.type_objet.data,
            bonus_ca=form.bonus_ca.data,
            bonus_force=form.bonus_force.data,
            bonus_dexterite=form.bonus_dexterite.data
        )
        db.session.add(item)
        db.session.commit()
        invitem = InventoryItem(character_id=current_user.character.id, item_id=item.id, quantite=form.quantite.data)
        db.session.add(invitem)
        db.session.commit()
        flash("Item personnalisé ajouté à l'inventaire !", 'success')
        return redirect(url_for('player.character_sheet'))
    return render_template('player/add_item.html', form=form)



@player_bp.route('/character/hp_minus', methods=['POST'])
@login_required
def hp_minus():
    character = current_user.character
    if character and character.vie_actuelle > 0:
        character.vie_actuelle = max(0, character.vie_actuelle - 1)
        db.session.commit()
        flash("Vous avez perdu 1 point de vie.", "warning")
    return redirect(url_for('player.character_sheet'))

@player_bp.route('/character/hp_plus', methods=['POST'])
@login_required
def hp_plus():
    character = current_user.character
    if character and character.vie_actuelle < character.vie_max:
        character.vie_actuelle = min(character.vie_max, character.vie_actuelle + 1)
        db.session.commit()
        flash("Vous avez gagné 1 point de vie.", "success")
    return redirect(url_for('player.character_sheet'))

def calc_degats_preview(character, competence):
    stat_val = getattr(character, competence.stat_modif, 0)
    return int(competence.degat_base + competence.coeff_stat * (stat_val / max(1, competence.diviseur)))

@player_bp.route('/competence/add', methods=['GET', 'POST'])
@login_required
def add_competence():
    form = AddCompetenceForm()
    preview=None
    character=current_user.character

    # Calcul du preview de dégâts dynamique côté Flask (possibilité JS en +)
    if form.is_submitted():
        stat_val = getattr(character, form.stat_modif.data or 'force', 0)
        preview = form.degat_base.data + form.coeff_stat.data * (stat_val / max(1, form.diviseur.data))

    if form.validate_on_submit():
        comp = Competence(
            character_id=character.id,
            nom=form.nom.data,
            description=form.description.data,
            cout_mana=form.cout_mana.data,
            degat_base=form.degat_base.data,
            stat_modif=form.stat_modif.data,
            coeff_stat=form.coeff_stat.data,
            diviseur=form.diviseur.data
        )
        db.session.add(comp)
        db.session.commit()
        flash("Compétence ajoutée !", 'success')
        return redirect(url_for('player.character_sheet'))
    return render_template('player/add_competence.html', form=form, preview=preview)


@player_bp.route('/inventory/equip/<int:inventory_item_id>', methods=['POST'])
@login_required
def equip_item(inventory_item_id):
    invitem = InventoryItem.query.get_or_404(inventory_item_id)
    invitem.equipe = not invitem.equipe  # toggle équipe/déséquipe
    db.session.commit()
    # Redirige bien vers la fiche personnage
    return redirect(url_for('player.character_sheet'))


@player_bp.route('/inventory')
@login_required
def view_inventory():
    if not current_user.character:
        flash('Vous devez créer un personnage.', 'warning')
        return redirect(url_for('player.create_character'))

    character = current_user.character
    inventory_items = InventoryItem.query.filter_by(character_id=character.id).all()
    return render_template('player/view_inventory.html', character=character, inventory_items=inventory_items)



@player_bp.route('/create-character', methods=['GET', 'POST'])
@login_required
def create_character():
    form = CreateCharacterForm()
    if form.validate_on_submit():
        nom = form.nom.data
        age = form.age.data
        sexe = form.sexe.data
        race = form.race.data
        print(form)
        classe = form.classe.data

        character = Character(
            user_id=current_user.id,
            nom=nom,
            age=age,
            sexe=sexe,
            race=race,
            classe=classe
        )
        db.session.add(character)
        db.session.commit()

        character.appliquer_stats_raciales()
        db.session.commit()

        character.ajouter_talents_raciaux()
        db.session.commit()

        flash('Personnage créé avec succès !')
        return redirect(url_for('player.character_sheet'))
    return render_template('player/create_character.html', form=form)


@player_bp.route('/character/edit', methods=['GET', 'POST'])
@login_required
def edit_character():
    if not current_user.character:
        flash('Vous devez créer un personnage.', 'warning')
        return redirect(url_for('player.create_character'))

    character = current_user.character
    form = EditOwnStatsForm(obj=character)

    if form.validate_on_submit():
        # Mettre à jour toutes les informations
        character.nom = form.nom.data
        character.age = form.age.data
        character.sexe = form.sexe.data

        # Mettre à jour les stats
        character.force = form.force.data
        character.rapidite = form.rapidite.data
        character.chance = form.chance.data
        character.constitution = form.constitution.data
        character.perception = form.perception.data
        character.intelligence = form.intelligence.data
        character.dexterite = form.dexterite.data
        character.charisme = form.charisme.data

        # Mettre à jour vie et mana actuelles
        character.vie_actuelle = min(form.vie_actuelle.data, character.vie_max)
        character.mana_actuelle = min(form.mana_actuelle.data, character.mana_max)

        db.session.commit()
        flash('Fiche personnage mise à jour avec succès!', 'success')
        return redirect(url_for('player.character_sheet'))

    return render_template('player/edit_character.html', form=form, character=character)


@player_bp.route('/character/talents')
@login_required
def view_my_talents():
    if not current_user.character:
        flash('Vous devez créer un personnage.', 'warning')
        return redirect(url_for('player.create_character'))

    character = current_user.character
    return render_template('player/view_talents.html', character=character)

@player_bp.route('/character/talents/add', methods=['GET', 'POST'])
@login_required
def add_talent():
    if not current_user.character:
        flash('Vous devez créer un personnage.')
        return redirect(url_for('player.create_character'))

    form = AddTalentForm()
    if form.validate_on_submit():
        master = TalentMaster.query.get(form.talent_id.data)
        talent = Talent(
            character_id=current_user.character.id,
            nom=master.nom,
            description=master.description,
            origine="appris",
            palier_actuel="Novice"
        )
        db.session.add(talent)
        db.session.commit()
        flash(f"Talent {master.nom} ajouté !")
        return redirect(url_for('player.view_my_talents'))
    return render_template('player/add_talent.html', form=form, character=current_user.character)

@player_bp.route('/talent/<int:id>/add_exp', methods=['POST'])
@login_required
def add_talent_exp_player(id):
    talent = Talent.query.get_or_404(id)

    # Vérifier que le talent appartient au joueur
    if talent.character.user_id != current_user.id:
        flash('Accès refusé.', 'danger')
        return redirect(url_for('player.character_sheet'))

    montant = int(request.form.get('montant', 1))
    peut_progresser = talent.ajouter_experience(montant)

    if peut_progresser:
        flash(f'{talent.nom} a atteint le maximum du palier {talent.palier_actuel}! '
              f'Condition requise: {talent.condition_passage}', 'warning')
    else:
        flash(f'{montant} point(s) d\'expérience ajouté(s) à {talent.nom}.', 'success')

    return redirect(url_for('player.view_my_talents'))


@player_bp.route('/character')
@login_required
def character_sheet():
    if not current_user.character:
        flash('Vous devez d\'abord créer un personnage.', 'warning')
        return redirect(url_for('player.create_character'))

    character = current_user.character
    print(character.ca)
    return render_template('player/character_sheet.html', character=character, calc_degats_preview=calc_degats_preview)


@player_bp.route('/allocate-points', methods=['GET', 'POST'])
@login_required
def allocate_points():
    character = current_user.character

    if not character:
        flash('Vous devez créer un personnage.', 'warning')
        return redirect(url_for('player.create_character'))

    if character.points_disponibles < 5:
        flash('Vous n\'avez pas assez de points à allouer.', 'warning')
        return redirect(url_for('player.character_sheet'))

    form = AllocatePointsForm()

    if form.validate_on_submit():
        character.force += form.force.data
        character.rapidite += form.rapidite.data
        character.chance += form.chance.data
        character.constitution += form.constitution.data
        character.perception += form.perception.data
        character.intelligence += form.intelligence.data
        character.dexterite += form.dexterite.data
        character.charisme += form.charisme.data

        character.points_disponibles -= 5
        db.session.commit()

        flash('Points alloués avec succès!', 'success')
        return redirect(url_for('player.character_sheet'))

    return render_template('player/allocate_points.html', form=form, character=character)




@player_bp.route('/creature/add', methods=['GET', 'POST'])
@login_required
def add_creature():
    form = AddCreatureForm()
    if form.validate_on_submit():
        creature = Character(
            nom=form.nom.data,
            race=form.race.data,
            niveau=form.niveau.data,
            force=form.force.data,
            mana=form.mana.data,
            rapidite=form.rapidite.data,
            chance=form.chance.data,
            constitution=form.constitution.data,
            perception=form.perception.data,
            intelligence=form.intelligence.data,
            dexterite=form.dexterite.data,
            charisme=form.charisme.data,
            user_id=current_user.id,
            owner_id=current_user.character.id
        )
        db.session.add(creature)
        db.session.commit()
        flash("Créature ajoutée avec succès !", "success")
        return redirect(url_for('player.character_sheet'))
    return render_template('player/add_creature.html', form=form)
