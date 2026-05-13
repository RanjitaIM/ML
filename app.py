import os
import numpy as np
import pandas as pd
from flask import Flask, request, render_template, redirect, url_for, session
import pickle

app = Flask(__name__)
app.secret_key = os.urandom(24)
model = pickle.load(open('model.pkl', 'rb'))

@app.route('/')
def root():
    if not session.get('registered'):
        return redirect(url_for('register'))
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return redirect(url_for('index'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    register_text = None
    if request.method == 'POST':
        session['registered'] = True
        session['user'] = {
            'first_name': request.form.get('first_name'),
            'last_name': request.form.get('last_name'),
            'email': request.form.get('email'),
            'password': request.form.get('password')
        }
        return redirect(url_for('login'))
    if session.get('registered') and not session.get('logged_in'):
        return redirect(url_for('login'))
    return render_template('register.html', register_text=register_text)

@app.route('/login', methods=['GET', 'POST'])
def login():
    login_text = None
    if request.method == 'POST':
        if not session.get('registered'):
            login_text = 'Please register first before logging in.'
        else:
            user = session.get('user', {})
            email = request.form.get('email')
            password = request.form.get('password')
            if email == user.get('email') and password == user.get('password'):
                session['logged_in'] = True
                return redirect(url_for('index'))
            login_text = 'Invalid credentials. Please try again.'
    elif not session.get('registered'):
        login_text = 'Please register first before logging in.'
    return render_template('login.html', login_text=login_text)

@app.route('/index')
def index():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return render_template('index.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('register'))

@app.route('/predict',methods=['POST'])
def predict():
    if not session.get('logged_in'):
        return redirect(url_for('register'))

    input_features = [int(x) for x in request.form.values()]
    features_value = [np.array(input_features)]

    features_name = ['clump_thickness', 'uniform_cell_size', 'uniform_cell_shape',
         'marginal_adhesion', 'single_epithelial_size', 'bare_nuclei',
         'bland_chromatin', 'normal_nucleoli', 'mitoses']

    df = pd.DataFrame(features_value, columns=features_name)
    output = model.predict(df)

    if output == 4:
        res_val = "Breast cancer"
    else:
        res_val = "no Breast cancer"

    return render_template('index.html', prediction_text='Patient has {}'.format(res_val))

if __name__ == "__main__":
  app.run() 