from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.models import User, Character, InventoryItem, Talent, Competence, Item
from app.forms import EditCharacterForm, AddItemForm, AddTalentForm, AddCompetenceForm

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Accès refusé. Vous devez être administrateur.', 'danger')
            return redirect(url_for('player.index'))
        return f(*args, **kwargs)

    return decorated_function


@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    characters = Character.query.all()
    users = User.query.all()
    return render_template('admin/dashboard.html', characters=characters, users=users)


@admin_bp.route('/character/<int:id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_character(id):
    character = Character.query.get_or_404(id)
    form = EditCharacterForm(obj=character)

    if form.validate_on_submit():
        form.populate_obj(character)
        db.session.commit()
        flash(f'Personnage {character.nom} modifié avec succès!', 'success')
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/edit_character.html', form=form, character=character)


@admin_bp.route('/character/<int:id>/add_exp', methods=['POST'])
@login_required
@admin_required
def add_exp(id):
    character = Character.query.get_or_404(id)
    montant = int(request.form.get('montant', 1))

    niveau_up = character.ajouter_experience(montant)

    if niveau_up:
        flash(f'{character.nom} est monté au niveau {character.niveau}! 5 points disponibles.', 'success')
    else:
        flash(f'{montant} point(s) d\'expérience ajouté(s) à {character.nom}.', 'info')

    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/character/<int:id>/add_item', methods=['GET', 'POST'])
@login_required
@admin_required
def add_item(id):
    character = Character.query.get_or_404(id)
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
        invitem = InventoryItem(character_id=character.id, item_id=item.id, quantite=form.quantite.data)
        db.session.add(invitem)
        db.session.commit()
        flash("Item personnalisé ajouté à l'inventaire !", 'success')
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/add_item.html', form=form, character=character)


@admin_bp.route('/character/<int:id>/delete_item/<int:item_id>', methods=['POST'])
@login_required
@admin_required
def delete_item(id, item_id):
    item = InventoryItem.query.get_or_404(item_id)
    if item.character_id == id:
        db.session.delete(item)
        db.session.commit()
        flash('Objet supprimé.', 'info')
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/character/<int:id>/add_talent', methods=['GET', 'POST'])
@login_required
@admin_required
def add_talent(id):
    character = Character.query.get_or_404(id)
    form = AddTalentForm()

    if form.validate_on_submit():
        talent = Talent(
            character_id=character.id,
            nom=form.nom.data,
            description=form.description.data,
            origine=form.origine.data
        )
        db.session.add(talent)
        db.session.commit()
        flash(f'Talent {talent.nom} ajouté au palier {talent.palier_actuel}!', 'success')
        return redirect(url_for('admin.view_talents', id=character.id))

    return render_template('admin/add_talent.html', form=form, character=character)


@admin_bp.route('/character/<int:id>/talents')
@login_required
@admin_required
def view_talents(id):
    character = Character.query.get_or_404(id)
    return render_template('admin/view_talents.html', character=character)


@admin_bp.route('/talent/<int:talent_id>/add_exp', methods=['POST'])
@admin_required
def add_talent_exp(talent_id):
    talent = Talent.query.get_or_404(talent_id)
    montant = int(request.form.get('montant', 1))

    peut_progresser = talent.ajouter_experience(montant)

    if peut_progresser:
        flash(f'{talent.nom} a atteint le maximum! Méthode/Exploit requis pour passer au palier supérieur.', 'warning')
    else:
        flash(f'{montant} point(s) d\'expérience ajouté(s) à {talent.nom}.', 'info')

    return redirect(url_for('admin.view_talents', id=talent.character_id))

@admin_bp.route('/character/<int:id>')
@login_required  # Tu peux aussi rajouter un @adminrequired si c'est seulement pour les admin !
@admin_required

def charactersheet_view(id):
    character = Character.query.get_or_404(id)
    return render_template('admin/character_sheet.html', character=character, calc_degats_preview=calc_degats_preview)


def calc_degats_preview(character, competence):
    stat_val = getattr(character, competence.stat_modif, 0)
    return int(competence.degat_base + competence.coeff_stat * (stat_val / max(1, competence.diviseur)))

@admin_bp.route('/talent/<int:talent_id>/valider_palier', methods=['POST'])
@login_required
@admin_required
def valider_palier_talent(talent_id):
    talent = Talent.query.get_or_404(talent_id)

    if talent.monter_palier(valide_par_admin=True):
        flash(f'{talent.nom} est passé au palier {talent.palier_actuel}!', 'success')
    else:
        flash('Impossible de monter le palier.', 'danger')

    return redirect(url_for('admin.view_talents', id=talent.character_id))


@admin_bp.route('/talent/<int:talent_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_talent(talent_id):
    talent = Talent.query.get_or_404(talent_id)
    character_id = talent.character_id
    db.session.delete(talent)
    db.session.commit()
    flash('Talent supprimé.', 'info')
    return redirect(url_for('admin.view_talents', id=character_id))


@admin_bp.route('/character/<int:id>/add_competence', methods=['GET', 'POST'])
@login_required
@admin_required
def add_competence(id):
    character = Character.query.get_or_404(id)
    form = AddCompetenceForm()

    if form.validate_on_submit():
        competence = Competence(
            character_id=character.id,
            nom=form.nom.data,
            niveau=form.niveau.data,
            description=form.description.data
        )
        db.session.add(competence)
        db.session.commit()
        flash(f'Compétence {competence.nom} ajoutée!', 'success')
        return redirect(url_for('admin.dashboard'))

    return render_template('admin/add_competence.html', form=form, character=character)
