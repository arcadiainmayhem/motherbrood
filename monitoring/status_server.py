from core.installationConstants import STATUS_SERVER_PORT
from flask import Flask , render_template , redirect , jsonify
from monitoring.status_logger import get_snapshot , get_error_report ,COMMANDS , add_event
import threading
import time


#creating flask application
app = Flask(__name__)


#what should it be doing

#check current cicadas + params
#check messages to PD

#check panel messages to PD
#current button presses

#current gesture

#installation states

#Current LED


@app.route("/")
def index():
    return render_template("monitoring_status.html")



@app.route("/status")
def check_status():
    return jsonify(get_snapshot())

@app.route("/error")
def get_errors():
    return jsonify(get_error_report()) 

@app.route("/shutdown",methods=["POST"])
def shutdown():
    COMMANDS["shutdown"] = True
    add_event("shutdown_requested") 
    return "ok"

@app.route("/restart",methods=["POST"])
def restart():
    COMMANDS["restart"] = True
    add_event("restart_requested") 
    return "ok"

def _run():
    app.run(host = "0.0.0.0" , 
            port = STATUS_SERVER_PORT , 
            debug = False ,
            use_reloader = False)

def start_status_server():
    server_thread = threading.Thread(target= _run,
                     daemon= True,
                     )
    server_thread.start()