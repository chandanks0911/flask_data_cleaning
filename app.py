from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from crud import get_columns, clean_and_update_table
import configparser
import os
import logging

app = Flask(__name__)
CORS(app)

config = configparser.ConfigParser()

base_dir = os.path.dirname(os.path.abspath(__file__))
config_path = os.path.join(base_dir, "config.ini")

if os.path.exists(config_path):
    config.read(config_path)
else:
    logging.warning("config.ini not found. Using default values.")

server_host = config.get('server', 'host', fallback='127.0.0.1')
server_port = config.getint('server', 'port', fallback=5000)
debug_mode = config.getboolean('server', 'debug', fallback=False)

log_file_path = os.path.join(base_dir, "app.log")

log_dir = os.path.dirname(log_file_path)
if not os.path.exists(log_dir):
    os.makedirs(log_dir)

logging.basicConfig(
    level=logging.DEBUG,  # Log everything (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(log_file_path),  # Log to a file
        logging.StreamHandler()  # Log to console
    ]
)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/get_columns/<table_name>", methods=["GET"])
def fetch_columns(table_name):
    try:
        columns = get_columns(table_name)
        return jsonify(columns)
    except Exception as e:
        logging.error(f"Error fetching columns for {table_name}: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route("/clean_data", methods=["POST"])
def clean_data():
    request_data = request.get_json()
    if not request_data:
        return jsonify({"error": "Invalid request"}), 400
    try:
        cleaned_data = clean_and_update_table(request_data)
        return jsonify(cleaned_data)
    except Exception as e:
        logging.error(f"Error cleaning data: {str(e)}")
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host=server_host, port=server_port, debug=debug_mode)
