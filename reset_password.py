from app import create_app, db
from app.models import User

# Initialize the app to access the database
app = create_app()

with app.app_context():
    # 1. Find the admin user
    user = User.query.filter_by(staff_id='ADM001').first()
    
    if user:
        # 2. Set the password again (this generates a fresh hash for YOUR system)
        print(f"Found user: {user.name}")
        user.set_password('admin123') 
        db.session.commit()
        print("Password successfully reset to: admin123")
    else:
        print("Error: User ADM001 not found in database.")