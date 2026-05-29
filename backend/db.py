import pymysql
import pymysql.cursors
from flask import g

DB_HOST = '127.0.0.1'
DB_NAME = 'venue_booking_db'
DB_USER = 'root'
DB_PASS = 'Ch@200207'

def get_db():
    if 'db' not in g:
        g.db = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASS,
            database=DB_NAME,
            cursorclass=pymysql.cursors.DictCursor
        )
    return g.db

def close_db(error):
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_app(app):
    app.teardown_appcontext(close_db)
