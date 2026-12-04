import os, sqlite3
from pathlib import Path
from functools import wraps
from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from dotenv import load_dotenv
from src.ml import HousingProject
ROOT=Path(__file__).resolve().parent
load_dotenv(ROOT/'.env')
app=Flask(__name__); app.secret_key=os.getenv('SECRET_KEY','development-key-change-me')
project=HousingProject(ROOT); DB=ROOT/'data'/'users.db'
def connect():
    DB.parent.mkdir(exist_ok=True); c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
    c.execute('CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,email TEXT UNIQUE,password_hash TEXT)'); return c
def auth(f):
    @wraps(f)
    def inner(*a,**k): return f(*a,**k) if session.get('uid') else redirect(url_for('login'))
    return inner
@app.get('/')
def home(): return redirect(url_for('dashboard' if session.get('uid') else 'login'))
@app.route('/register',methods=['GET','POST'])
def register():
    if request.method=='POST':
        email=request.form.get('email','').strip().lower(); pw=request.form.get('password','')
        if '@' not in email or len(pw)<8: flash('Use a valid email and password of at least 8 characters.','error')
        else:
            try:
                with connect() as c: c.execute('INSERT INTO users(email,password_hash) VALUES(?,?)',(email,generate_password_hash(pw)))
                flash('Account created. Sign in to continue.','success'); return redirect(url_for('login'))
            except sqlite3.IntegrityError: flash('That email already has an account.','error')
    return render_template('auth.html',mode='Create account')
@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        with connect() as c: user=c.execute('SELECT * FROM users WHERE email=?',(request.form.get('email','').strip().lower(),)).fetchone()
        if user and check_password_hash(user['password_hash'],request.form.get('password','')):
            session.clear(); session['uid']=user['id']; session['email']=user['email']; return redirect(url_for('dashboard'))
        flash('Email or password is incorrect.','error')
    return render_template('auth.html',mode='Welcome back')
@app.get('/logout')
def logout(): session.clear(); return redirect(url_for('login'))
@app.get('/dashboard')
@auth
def dashboard():
    try: info=project.summary(); error=None
    except Exception as e: info=None; error=str(e)
    return render_template('dashboard.html',info=info,error=error)
@app.get('/explore')
@auth
def explore():
    try:
        d=project.data(); stats=d.describe().round(2).to_html(classes='data-table'); corr=d.corr().round(2).to_html(classes='data-table')
        return render_template('explore.html',stats=stats,corr=corr,rows=len(d))
    except Exception as e: flash(str(e),'error'); return redirect(url_for('dashboard'))
@app.get('/models')
@auth
def models():
    try: scores=project.train()
    except Exception as e: flash(str(e),'error'); return redirect(url_for('dashboard'))
    return render_template('models.html',scores=scores)
@app.route('/predict',methods=['GET','POST'])
@auth
def predict():
    result=None
    if request.method=='POST':
        try: result=project.predict({k:float(request.form[k]) for k in project.features})
        except Exception as e: flash(f'Enter valid numbers for every feature. {e}','error')
    return render_template('predict.html',features=project.features,result=result)
if __name__=='__main__': app.run(debug=os.getenv('FLASK_DEBUG')=='1')
