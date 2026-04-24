from flask import Flask, request, jsonify
import datetime
import mysql.connector

app = Flask(__name__)

# MySQL configuration
mysql_config = {
    "host": "localhost",
    "user": "root",
    "password": "root",
    "database": "cam_city",
}


# Establish MySQL connection
try:
    conn = mysql.connector.connect(**mysql_config)
    cursor = conn.cursor()
except mysql.connector.Error as err:
    print("Error connecting to MySQL:", err)


@app.route("/data", methods=["POST"])
def receive_data():
    data = request.json
    if data is None:
        return jsonify({"error": "Invalid JSON"}), 400

    # Check if required fields are present
    if "deviceId" not in data or "dataType" not in data or "data" not in data:
        return jsonify({"error": "Missing required fields"}), 400

    device_id = data["deviceId"]
    data_type = data["dataType"]
    inner_data = data["data"]

    # Check if required fields in 'data' are present
    if "value" not in inner_data:
        return jsonify({"error": "Missing required fields in data"}), 400

    value = inner_data["value"]
    timestamp = datetime.datetime.now()

    # Insert data into MySQL table
    try:
        sql = "INSERT INTO device_data (deviceId, dataType, value, timestamp) VALUES (%s, %s, %s, %s)"
        val = (device_id, data_type, value, timestamp)
        cursor.execute(sql, val)
        conn.commit()
        print("Data inserted into MySQL table successfully")
    except mysql.connector.Error as err:
        print("Error inserting data into MySQL:", err)
        conn.rollback()

    return (
        jsonify(
            {"message": "Data received and inserted into MySQL table successfully"}
        ),
        200,
    )


if __name__ == "__main__":
    app.run(debug=True, port=8080)
