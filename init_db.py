from app import create_app, db
from app.models import Role, User

app = create_app()

with app.app_context():
    db.create_all()
    
    # Create Roles
    admin_role = Role.query.filter_by(name='admin').first()
    if not admin_role:
        admin_role = Role(name='admin')
        db.session.add(admin_role)
        
    user_role = Role.query.filter_by(name='user').first()
    if not user_role:
        user_role = Role(name='user')
        db.session.add(user_role)
    
    db.session.commit()
    
    # Create Default Admin User
    admin_user = User.query.filter_by(username='admin').first()
    if not admin_user:
        admin_user = User(username='admin', role=admin_role)
        admin_user.set_password('admin123') # Default password
        db.session.add(admin_user)
        print("Admin user created (username: admin, password: admin123)")
    
    db.session.commit()
    print("Database initialized.")
