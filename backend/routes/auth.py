from flask import render_template, request, redirect, url_for, session, flash
import bcrypt
import pymysql
from db import get_db

def init_auth_routes(app):
    @app.route('/', methods=['GET', 'POST'])
    def login():
        if 'user' in session:
            if session['user']['role'] == 'Admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('user_dashboard'))

        if request.method == 'POST':
            email = request.form.get('email', '').strip().lower()
            password = request.form.get('password', '')

            if not email.endswith('@gmail.com'):
                flash('Enter a registered Gmail address.', 'error')
            elif not password:
                flash('Enter your password.', 'error')
            else:
                db = get_db()
                with db.cursor() as cursor:
                    cursor.execute('''
                        SELECT u.user_id, u.name, u.email, u.password_hash, u.designation, u.role, c.campus_name, u.campus_id 
                        FROM users u 
                        LEFT JOIN campuses c ON c.campus_id = u.campus_id 
                        WHERE u.email = %s
                    ''', (email,))
                    user = cursor.fetchone()

                    # PHP password_hash uses bcrypt. We replace $2y$ with $2b$ to make it compatible with python bcrypt.
                    if user and bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].replace('$2y$', '$2b$').encode('utf-8')):
                        session['user'] = {
                            'user_id': user['user_id'],
                            'name': user['name'],
                            'email': user['email'],
                            'designation': user['designation'],
                            'role': user['role'],
                            'campus_name': user['campus_name'],
                            'campus_id': user['campus_id']
                        }
                        flash('Logged in successfully.', 'success')
                        if user['role'] == 'Admin':
                            return redirect(url_for('admin_dashboard'))
                        return redirect(url_for('user_dashboard'))
                    else:
                        flash('Invalid Gmail or password.', 'error')

        return render_template('login.html', title='Login')

    @app.route('/logout')
    def logout():
        session.clear()
        return redirect(url_for('login'))
