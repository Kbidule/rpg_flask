from app import create_app, db
from app.models import User, Character
import click

app = create_app()


@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'Character': Character}


@app.cli.command('create-admin')
def create_admin_command():
    """Créer un utilisateur administrateur"""
    from getpass import getpass

    username = input('Nom d\'utilisateur admin: ')
    email = input('Email: ')
    password = getpass('Mot de passe: ')

    # Vérifier si l'utilisateur existe
    existing = User.query.filter_by(email=email).first()
    if existing:
        click.echo('Cet email existe déjà!')
        return

    admin = User(username=username, email=email, is_admin=True)
    admin.set_password(password)

    db.session.add(admin)
    db.session.commit()

    click.echo(f'Admin {username} créé avec succès!')


if __name__ == '__main__':
    app.run(debug=True)
