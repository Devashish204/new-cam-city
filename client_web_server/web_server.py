from flask import Flask, request, render_template
import mysql.connector
from datetime import datetime, date, timedelta

app = Flask(__name__)

# MySQL configuration
mysql_config = {
    "host": "localhost",
    "user": "root",
    "password": "root",
    "database": "cam_city_with_data",
}

# Establish MySQL connection
try:
    conn = mysql.connector.connect(**mysql_config)
    cursor = conn.cursor()
except mysql.connector.Error as err:
    print("Error connecting to MySQL:", err)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/query', methods=['POST'])
def query_data():
    device_id = request.form['device_id']
    cursor = conn.cursor()
    # Get start of the month
    start_of_month = date.today().replace(day=1)

    # Get today's date
    today = date.today()

    # Initialize dictionary to store day-wise savings
    day_savings = {}

    # Initialize variables for total time saved
    total_time_saved_seconds = 0

    # Execute query for each day between start_of_month and today
    current_date = start_of_month
    while current_date <= today:
        cursor.execute("SELECT timestamp, value FROM device_data WHERE deviceId = %s AND DATE(timestamp) = %s", (device_id, current_date))
        rows = cursor.fetchall()
        
        # Initialize variables for time calculation for current day
        day_time_saved_seconds = 0
        last_timestamp = None
        last_value = None

        for row in rows:
            timestamp, value = row
            if last_value is None:
                last_value = value
                last_timestamp = timestamp
            elif value != last_value:
                if value == "TURN_ON" and last_value == "TURN_OFF":
                    time_difference = (timestamp - last_timestamp).total_seconds()
                    if time_difference > 0:
                        day_time_saved_seconds += time_difference
                last_value = value
                last_timestamp = timestamp
        
        # Calculate total time saved for the current day
        day_savings[current_date] = day_time_saved_seconds / 3600
        total_time_saved_seconds += day_time_saved_seconds

        # Move to the next day
        current_date += timedelta(days=1)

    # Calculate total time saved in hours
    total_time_saved_hours = total_time_saved_seconds / 3600

    return render_template('result.html', total_time_saved_hours=total_time_saved_hours, day_savings=day_savings)

if __name__ == '__main__':
    app.run(debug=True, port=8081)