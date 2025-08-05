from flask import Flask, render_template, request, redirect, session, flash
import pickle
import mysql.connector
from config import DB_CONFIG

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# Load models
with open('knn_model.pkl', 'rb') as f:
    knn_model = pickle.load(f)
with open('svc_model.pkl', 'rb') as f:
    svc_model = pickle.load(f)

# DB connection
def get_db():
    return mysql.connector.connect(**DB_CONFIG)

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        db = get_db()
        cursor = db.cursor()
        cursor.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)", (name, email, password))
        db.commit()
        db.close()
        flash("Registered Successfully!")
        return redirect('/login')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cursor.fetchone()
        db.close()
        if user:
            session['user'] = user[1]
            return redirect('/chatbot')
        else:
            flash("Invalid credentials")
    return render_template('login.html')

@app.route('/chatbot', methods=['GET', 'POST'])
def chatbot():
    prediction = None
    if request.method == 'POST':
        symptoms = request.form.get('symptoms').split(',')
        encoded_input = [1 if s.strip().lower() in symptoms else 0 for s in ['fever', 'cough', 'fatigue', 'headache', 'nausea']]
        prediction = knn_model.predict([encoded_input])[0]
    return render_template('chatbot.html', prediction=prediction)

@app.route('/nearby')
def nearby():
    # Dummy hospital list
    hospitals = ["City Hospital", "Green Care Clinic", "Sunshine Health Center"]
    return render_template('nearby.html', hospitals=hospitals)

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')

if __name__ == "__main__":
    app.run(debug=True)