from flask import render_template, session
from db import get_db
from utils import login_required, admin_required, format_time

def init_dashboard_routes(app):
    @app.route('/user_dashboard')
    @login_required
    def user_dashboard():
        db = get_db()
        user_id = session['user']['user_id']
        with db.cursor() as cursor:
            cursor.execute('''
                SELECT b.*, v.venue_name, v.capacity, c.campus_name, u.name 
                FROM bookings b 
                JOIN venues v ON v.venue_id = b.venue_id 
                JOIN campuses c ON c.campus_id = v.campus_id 
                JOIN users u ON u.user_id = b.user_id 
                WHERE b.user_id = %s AND (b.event_date > CURRENT_DATE() OR (b.event_date = CURRENT_DATE() AND b.end_time >= CURRENT_TIME()))
                ORDER BY b.event_date DESC, b.start_time ASC, b.created_at DESC 
                LIMIT 8
            ''', (user_id,))
            recent = cursor.fetchall()
            for b in recent:
                b['start_time_str'] = format_time(b['start_time'])
                b['end_time_str'] = format_time(b['end_time'])
            
            cursor.execute("SELECT COUNT(*) as count FROM bookings WHERE user_id = %s AND status = 'Confirmed'", (user_id,))
            active_count = cursor.fetchone()['count']
            
        return render_template('user_dashboard.html', title='Dashboard', recent=recent, active_count=active_count)

    @app.route('/admin_dashboard')
    @admin_required
    def admin_dashboard():
        db = get_db()
        with db.cursor() as cursor:
            cursor.execute('SELECT COUNT(*) as c FROM campuses')
            campuses = cursor.fetchone()['c']
            cursor.execute('SELECT c.campus_name, COUNT(v.venue_id) as c FROM venues v,campuses c where v.campus_id = c.campus_id group by c.campus_id')
            venues = cursor.fetchall()
            cursor.execute('SELECT COUNT(*) as c FROM users')
            users = cursor.fetchone()['c']
            cursor.execute("SELECT COUNT(*) as c FROM bookings WHERE status = 'Confirmed'")
            bookings_count = cursor.fetchone()['c']
            
            cursor.execute('''
                SELECT b.*, u.name, v.venue_name, c.campus_name 
                FROM bookings b 
                JOIN users u ON u.user_id = b.user_id 
                JOIN venues v ON v.venue_id = b.venue_id 
                JOIN campuses c ON c.campus_id = v.campus_id 
                WHERE (b.event_date > CURRENT_DATE() OR (b.event_date = CURRENT_DATE() AND b.end_time >= CURRENT_TIME()))
                ORDER BY b.event_date DESC, b.start_time ASC, b.created_at DESC 
                LIMIT 8
            ''')
            recent = cursor.fetchall()
            for b in recent:
                b['start_time_str'] = format_time(b['start_time'])
                b['end_time_str'] = format_time(b['end_time'])
            
        stats = {'campuses': campuses, 'venues': venues, 'users': users, 'bookings': bookings_count}
        return render_template('admin_dashboard.html', title='Principal Dashboard', stats=stats, recent=recent)
