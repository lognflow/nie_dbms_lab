from flask import render_template, request, redirect, url_for, session, flash
import bcrypt
import pymysql
from db import get_db
from utils import admin_required

def init_admin_routes(app):
    @app.route('/manage_campuses', methods=['GET', 'POST'])
    @admin_required
    def manage_campuses():
        db = get_db()
        if request.method == 'POST':
            action = request.form.get('action')
            campus_id = request.form.get('campus_id', type=int, default=0)
            name = request.form.get('campus_name', '').strip()
            
            try:
                with db.cursor() as cursor:
                    if action == 'save' and name:
                        if campus_id > 0:
                            cursor.execute('UPDATE campuses SET campus_name = %s WHERE campus_id = %s', (name, campus_id))
                        else:
                            cursor.execute('INSERT INTO campuses (campus_name) VALUES (%s)', (name,))
                        flash('Campus saved.', 'success')
                    elif action == 'delete' and campus_id > 0:
                        cursor.execute('DELETE FROM campuses WHERE campus_id = %s', (campus_id,))
                        flash('Campus deleted.', 'success')
                db.commit()
            except pymysql.MySQLError:
                db.rollback()
                flash('Campus change failed. It may still be linked to records.', 'error')
                
            return redirect(url_for('manage_campuses'))
            
        with db.cursor() as cursor:
            cursor.execute('SELECT * FROM campuses ORDER BY campus_name')
            campuses = cursor.fetchall()
            
        return render_template('manage_campuses.html', title='Campus Management', campuses=campuses)

    @app.route('/manage_venues', methods=['GET', 'POST'])
    @admin_required
    def manage_venues():
        db = get_db()
        if request.method == 'POST':
            action = request.form.get('action')
            venue_id = request.form.get('venue_id', type=int, default=0)
            
            try:
                with db.cursor() as cursor:
                    if action == 'save':
                        campus_id = request.form.get('campus_id', type=int)
                        venue_name = request.form.get('venue_name', '').strip()
                        building_name = request.form.get('building_name', '').strip()
                        capacity = request.form.get('capacity', type=int)
                        
                        if venue_id > 0:
                            cursor.execute('UPDATE venues SET campus_id = %s, venue_name = %s, building_name = %s, capacity = %s WHERE venue_id = %s', 
                                           (campus_id, venue_name, building_name, capacity, venue_id))
                        else:
                            cursor.execute('INSERT INTO venues (campus_id, venue_name, building_name, capacity) VALUES (%s, %s, %s, %s)', 
                                           (campus_id, venue_name, building_name, capacity))
                        flash('Venue saved.', 'success')
                    elif action == 'delete' and venue_id > 0:
                        cursor.execute('DELETE FROM venues WHERE venue_id = %s', (venue_id,))
                        flash('Venue deleted.', 'success')
                db.commit()
            except pymysql.MySQLError:
                db.rollback()
                flash('Venue change failed. Check required fields and linked bookings.', 'error')
                
            return redirect(url_for('manage_venues'))
            
        with db.cursor() as cursor:
            cursor.execute('SELECT * FROM campuses ORDER BY campus_name')
            campuses = cursor.fetchall()
            cursor.execute('SELECT v.*, c.campus_name FROM venues v JOIN campuses c ON c.campus_id = v.campus_id ORDER BY c.campus_name, v.venue_name')
            venues = cursor.fetchall()
            
        return render_template('manage_venues.html', title='Venue Management', campuses=campuses, venues=venues)

    @app.route('/manage_users', methods=['GET', 'POST'])
    @admin_required
    def manage_users():
        db = get_db()
        if request.method == 'POST':
            action = request.form.get('action')
            user_id = request.form.get('user_id', type=int, default=0)
            
            try:
                with db.cursor() as cursor:
                    if action == 'save':
                        email = request.form.get('email', '').strip().lower()
                        if not email.endswith('@gmail.com'):
                            flash('Only Gmail addresses are allowed.', 'error')
                            return redirect(url_for('manage_users'))
                            
                        name = request.form.get('name', '').strip()
                        campus_id_raw = request.form.get('campus_id', '')
                        campus_id = int(campus_id_raw) if campus_id_raw else None
                        designation = request.form.get('designation', '').strip()
                        role = 'Admin' if request.form.get('role') == 'Admin' else 'User'
                        password = request.form.get('password', '')
                        
                        if user_id > 0:
                            if password:
                                hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                                hashed = hashed.replace('$2b$', '$2y$')
                                cursor.execute('UPDATE users SET name=%s, email=%s, password_hash=%s, campus_id=%s, designation=%s, role=%s WHERE user_id=%s',
                                               (name, email, hashed, campus_id, designation, role, user_id))
                            else:
                                cursor.execute('UPDATE users SET name=%s, email=%s, campus_id=%s, designation=%s, role=%s WHERE user_id=%s',
                                               (name, email, campus_id, designation, role, user_id))
                        else:
                            if not password:
                                flash('Password is required for new users.', 'error')
                                return redirect(url_for('manage_users'))
                            hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
                            hashed = hashed.replace('$2b$', '$2y$')
                            cursor.execute('INSERT INTO users (name, email, password_hash, campus_id, designation, role) VALUES (%s, %s, %s, %s, %s, %s)',
                                           (name, email, hashed, campus_id, designation, role))
                        flash('User saved.', 'success')
                    elif action == 'delete' and user_id > 0 and user_id != session['user']['user_id']:
                        cursor.execute('DELETE FROM users WHERE user_id = %s', (user_id,))
                        flash('User deleted.', 'success')
                db.commit()
            except pymysql.MySQLError:
                db.rollback()
                flash('User change failed.', 'error')
                
            return redirect(url_for('manage_users'))
            
        with db.cursor() as cursor:
            cursor.execute('SELECT * FROM campuses ORDER BY campus_name')
            campuses = cursor.fetchall()
            cursor.execute('SELECT u.*, c.campus_name FROM users u LEFT JOIN campuses c ON c.campus_id = u.campus_id ORDER BY u.role, u.name')
            users = cursor.fetchall()
            
        return render_template('manage_users.html', title='User Management', campuses=campuses, users=users)
