# seed_db.py
from app import create_app, db
from app.models import TalentMaster

app = create_app()

with app.app_context():
    print("🌟 Importation des talents...")
    TalentMaster.seed_from_json('talents.json')
    print(f"✅ Total: {TalentMaster.query.count()} talents disponibles")
    app.run(debug=True)