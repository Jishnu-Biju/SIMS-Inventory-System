from app import create_app

app = create_app()

if __name__ == '__main__':
    # Debug mode is ON for development, turn OFF for production
    app.run(debug=True)