from flask import render_template, request, redirect, url_for, session, flash
import datetime
import pymysql
from db import get_db
from utils import login_required, admin_required, format_time

def init_bookings_routes(app):
    @app.route('/history')
    @login_required
    def history():
        db = get_db()
        with db.cursor() as cursor:
            if session['user']['role'] == 'Admin':
                cursor.execute('''
                    SELECT b.*, u.name, v.venue_name, c.campus_name 
                    FROM bookings b 
                    JOIN users u ON u.user_id = b.user_id 
                    JOIN venues v ON v.venue_id = b.venue_id 
                    JOIN campuses c ON c.campus_id = v.campus_id 
                    WHERE (b.event_date > CURRENT_DATE() OR (b.event_date = CURRENT_DATE() AND b.end_time >= CURRENT_TIME()))
                    ORDER BY b.event_date DESC, b.start_time ASC, b.created_at DESC
                ''')
                title = 'Master History'
            else:
                cursor.execute('''
                    SELECT b.*, v.venue_name, c.campus_name, u.name 
                    FROM bookings b 
                    JOIN venues v ON v.venue_id = b.venue_id 
                    JOIN campuses c ON c.campus_id = v.campus_id 
                    JOIN users u ON u.user_id = b.user_id 
                    WHERE b.user_id = %s AND (b.event_date > CURRENT_DATE() OR (b.event_date = CURRENT_DATE() AND b.end_time >= CURRENT_TIME()))
                    ORDER BY b.event_date DESC, b.start_time ASC, b.created_at DESC
                ''', (session['user']['user_id'],))
                title = 'Booking History'
                
            bookings = cursor.fetchall()
            for b in bookings:
                b['start_time_str'] = format_time(b['start_time'])
                b['end_time_str'] = format_time(b['end_time'])
            
        return render_template('history.html', title=title, bookings=bookings)

    @app.route('/book_venue', methods=['GET', 'POST'])
    @login_required
    def book_venue():
        db = get_db()
        selectedCampus = request.args.get('campus_id') or session['user'].get('campus_id') or ''
        
        with db.cursor() as cursor:
            cursor.execute('SELECT * FROM campuses ORDER BY campus_name')
            campuses = cursor.fetchall()
            
            venues = []
            if selectedCampus:
                cursor.execute('SELECT * FROM venues WHERE campus_id = %s ORDER BY venue_name', (selectedCampus,))
                venues = cursor.fetchall()
                
        if request.method == 'POST':
            venue_id = request.form.get('venue_id', type=int, default=0)
            event_name = request.form.get('event_name', '').strip()
            purpose = request.form.get('purpose', '').strip()
            event_date = request.form.get('event_date', '')
            start_time = request.form.get('start_time', '').strip()
            end_time = request.form.get('end_time', '').strip()
            
            now = datetime.datetime.now()
            today_str = now.strftime('%Y-%m-%d')
            current_time_str = now.strftime('%H:%M')
            req_start_hm = start_time[:5]
            
            if venue_id <= 0 or not event_name or not purpose or not event_date or not start_time or not end_time:
                flash('Fill all booking fields correctly.', 'error')
            elif start_time >= end_time:
                flash('Start time must be before end time.', 'error')
            elif event_date < today_str or (event_date == today_str and req_start_hm < current_time_str):
                flash('You cannot book a venue in the past.', 'error')
            else:
                try:
                    db.begin()
                    with db.cursor() as cursor:
                        # Lock all confirmed bookings for this venue on the event date
                        cursor.execute('''
                            SELECT start_time, end_time FROM bookings 
                            WHERE venue_id = %s AND event_date = %s AND status = 'Confirmed' 
                            FOR UPDATE
                        ''', (venue_id, event_date))
                        existing_bookings = cursor.fetchall()
                        
                        overlap = False
                        req_start = start_time if len(start_time) == 8 else f"{start_time}:00"
                        req_end = end_time if len(end_time) == 8 else f"{end_time}:00"
                        
                        for eb in existing_bookings:
                            eb_start_full = f"{format_time(eb['start_time'])}:00"
                            eb_end_full = f"{format_time(eb['end_time'])}:00"
                            
                            if eb_start_full < req_end and eb_end_full > req_start:
                                overlap = True
                                break
                                
                        if overlap:
                            flash('This venue is already booked during the selected time period.', 'error')
                            db.rollback()
                        else:
                            cursor.execute('''
                                INSERT INTO bookings (user_id, venue_id, event_name, purpose, event_date, start_time, end_time, status)
                                VALUES (%s, %s, %s, %s, %s, %s, %s, 'Confirmed')
                            ''', (session['user']['user_id'], venue_id, event_name, purpose, event_date, start_time, end_time))
                            db.commit()
                            flash('Venue booked and confirmed instantly.', 'success')
                            return redirect(url_for('history'))
                            
                except pymysql.MySQLError as e:
                    db.rollback()
                    flash('Booking failed. Please try again.', 'error')

        current_date = datetime.date.today().strftime('%Y-%m-%d')
        selected_date = request.args.get('event_date', '')
        return render_template('book_venue.html', title='Book Venue', campuses=campuses, venues=venues, selectedCampus=selectedCampus, current_date=current_date, selected_date=selected_date)

    @app.route('/edit_booking', methods=['GET', 'POST'])
    @app.route('/edit_booking/<int:id>', methods=['GET', 'POST'])
    @admin_required
    def edit_booking(id=None):
        db = get_db()
        booking_id = request.form.get('booking_id', type=int) if request.method == 'POST' else request.args.get('id', type=int)
        if not booking_id:
            booking_id = id
            
        if not booking_id or booking_id <= 0:
            flash('Booking not found.', 'error')
            return redirect(url_for('history'))
            
        if request.method == 'POST':
            venue_id = request.form.get('venue_id', type=int)
            event_name = request.form.get('event_name', '').strip()
            purpose = request.form.get('purpose', '').strip()
            event_date = request.form.get('event_date', '')
            start_time = request.form.get('start_time', '').strip()
            end_time = request.form.get('end_time', '').strip()
            
            now = datetime.datetime.now()
            today_str = now.strftime('%Y-%m-%d')
            current_time_str = now.strftime('%H:%M')
            req_start_hm = start_time[:5]
            
            if not venue_id or venue_id <= 0 or not event_name or not purpose or not event_date or not start_time or not end_time:
                flash('Fill all booking fields correctly.', 'error')
            elif start_time >= end_time:
                flash('Start time must be before end time.', 'error')
            elif event_date < today_str or (event_date == today_str and req_start_hm < current_time_str):
                flash('You cannot book a venue in the past.', 'error')
            else:
                try:
                    db.begin()
                    with db.cursor() as cursor:
                        cursor.execute('SELECT status FROM bookings WHERE booking_id = %s FOR UPDATE', (booking_id,))
                        current = cursor.fetchone()
                        if not current:
                            flash('Booking not found.', 'error')
                            db.rollback()
                            return redirect(url_for('history'))
                            
                        # Lock all confirmed bookings for this venue on the event date, excluding current booking
                        cursor.execute('''
                            SELECT start_time, end_time FROM bookings 
                            WHERE venue_id = %s AND event_date = %s AND status = 'Confirmed' AND booking_id != %s
                            FOR UPDATE
                        ''', (venue_id, event_date, booking_id))
                        existing_bookings = cursor.fetchall()
                        
                        overlap = False
                        req_start = start_time if len(start_time) == 8 else f"{start_time}:00"
                        req_end = end_time if len(end_time) == 8 else f"{end_time}:00"
                        
                        for eb in existing_bookings:
                            eb_start_full = f"{format_time(eb['start_time'])}:00"
                            eb_end_full = f"{format_time(eb['end_time'])}:00"
                            
                            if eb_start_full < req_end and eb_end_full > req_start:
                                overlap = True
                                break
                                
                        if overlap:
                            flash('This venue is already booked during the selected time period.', 'error')
                            db.rollback()
                        else:
                            cursor.execute('''UPDATE bookings SET venue_id=%s, event_name=%s, purpose=%s, event_date=%s, start_time=%s, end_time=%s WHERE booking_id=%s''',
                                           (venue_id, event_name, purpose, event_date, start_time, end_time, booking_id))
                            db.commit()
                            flash('Booking modified successfully.', 'success')
                            return redirect(url_for('history'))
                except pymysql.MySQLError as e:
                    db.rollback()
                    flash('Booking update failed.', 'error')
                    
        with db.cursor() as cursor:
            cursor.execute('SELECT b.*, u.name FROM bookings b JOIN users u ON u.user_id = b.user_id WHERE b.booking_id = %s', (booking_id,))
            booking = cursor.fetchone()
            if not booking:
                flash('Booking not found.', 'error')
                return redirect(url_for('history'))
                
            booking['start_time'] = format_time(booking['start_time'])
            booking['end_time'] = format_time(booking['end_time'])
                
            cursor.execute('SELECT v.*, c.campus_name FROM venues v JOIN campuses c ON c.campus_id = v.campus_id ORDER BY c.campus_name, v.venue_name')
            venues = cursor.fetchall()
            
        return render_template('edit_booking.html', title='Modify Booking', booking=booking, venues=venues)

    @app.route('/cancel_booking', methods=['POST'])
    @login_required
    def cancel_booking():
        db = get_db()
        booking_id = request.form.get('booking_id', type=int, default=0)
        reason = request.form.get('cancel_reason', '').strip()
        
        if booking_id <= 0 or not reason:
            flash('A cancellation reason is required.', 'error')
            return redirect(url_for('history'))
            
        try:
            with db.cursor() as cursor:
                if session['user']['role'] == 'Admin':
                    rows = cursor.execute("UPDATE bookings SET status = 'Cancelled', cancel_reason = %s WHERE booking_id = %s AND status = 'Confirmed'", (reason, booking_id))
                else:
                    rows = cursor.execute("UPDATE bookings SET status = 'Cancelled', cancel_reason = %s WHERE booking_id = %s AND status = 'Confirmed' AND user_id = %s", (reason, booking_id, session['user']['user_id']))
                    
                if rows == 1:
                    flash('Booking cancelled and slot released.', 'success')
                else:
                    flash('Unable to cancel that booking.', 'error')
            db.commit()
        except pymysql.MySQLError:
            db.rollback()
            flash('Unable to cancel that booking.', 'error')
            
        return redirect(url_for('history'))

    @app.route('/calendar')
    @login_required
    def calendar():
        return render_template('calendar.html', title='Calendar')

    @app.route('/api/bookings')
    @login_required
    def api_bookings():
        db = get_db()
        with db.cursor() as cursor:
            cursor.execute('''
                SELECT b.booking_id, b.event_date, b.event_name, b.purpose, b.start_time, b.end_time, 
                       v.venue_name, c.campus_name, u.name as user_name, u.designation
                FROM bookings b
                JOIN venues v ON v.venue_id = b.venue_id
                JOIN campuses c ON c.campus_id = v.campus_id
                JOIN users u ON u.user_id = b.user_id
                WHERE b.status = 'Confirmed'
                ORDER BY b.event_date ASC, b.start_time ASC
            ''')
            rows = cursor.fetchall()
            
            bookings_list = []
            for row in rows:
                bookings_list.append({
                    'booking_id': row['booking_id'],
                    'event_date': str(row['event_date']),
                    'event_name': row['event_name'],
                    'purpose': row['purpose'],
                    'start_time': format_time(row['start_time']),
                    'end_time': format_time(row['end_time']),
                    'venue_name': row['venue_name'],
                    'campus_name': row['campus_name'],
                    'user_name': row['user_name'],
                    'designation': row['designation']
                })
        return {'bookings': bookings_list}
