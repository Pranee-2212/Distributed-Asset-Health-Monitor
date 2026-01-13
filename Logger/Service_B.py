from flask import Flask, jsonify, request
import mysql.connector
import dotenv 
import os 


dotenv.load_dotenv()
port= os.getenv("LOGGER_PORT")


app=Flask(__name__)
from flask_cors import CORS
CORS(app)

def open_db_connection():
    try:
        log_connection=mysql.connector.connect(
            host=os.getenv("HOST"),
            user=os.getenv("USER"),
            password=os.getenv("PASSWORD"),   
            database=os.getenv("LOG_DB")
        )
        return log_connection
    except Exception as e:
        raise e
    
def close_db_connection(connection):
    try:
        if connection.is_connected():
            connection.close()
    except Exception as e:
        raise e

# The Check Integrity Function is to Prevent Bad Data From Being Logged 
# It check for the presaence of required feild and also checks for valid status codes 

def Check_integrity(data):
   try:
       if(not data):
          raise ValueError("No Data provided")
       else:
          if(data.get("asset_id") is None or data.get("status_code")is None or data.get("timestamp")is None or data.get("latency_ms")is None ):
            raise ValueError("Missing required fields")
          
          elif data.get("status_code")>599 or data.get("status_code")<100:
                     raise ValueError("Invalid Status Code")
          elif data.get("latency_ms")<0:
                     raise ValueError("Invalid Latency Value")
          
          else:
              
               return {
                   "result":True,
                   "issue":None
               }
   except Exception as e:
            return {
                "result":False,
                "issue":str(e)
            }

# This function is log the passed json data to mySQL Database to user it for future analysis 
def log_data(data):
    try :
      log_connection=open_db_connection()
      log_cursor=log_connection.cursor()
      log_query=f"Insert into health_logs (asset_id,status_code,checked_at,latency_ms) values ({data.get('asset_id')},{data.get('status_code')},{data.get('timestamp')},{data.get('latency_ms')})"
      log_cursor.execute(log_query)
      log_connection.commit()
      print("Data Logged Successfully")
      close_db_connection(log_connection)
    except Exception as e:
        raise e

########################################################
#####################Main Route#########################
########################################################
@app.route("/log_state",methods=["POST"])
def log_state():
  try:
    data=request.get_json()
    Integrity_test=Check_integrity(data)
    if not Integrity_test["result"]:
          raise ValueError(Integrity_test["issue"])
    try :
        log_data(data)
    except Exception as e:
        return jsonify({
            "status_code":500,
            "message":"Logging Failed",
            "error":str(e)
        })
  except Exception as e:
    return jsonify({
        "status_code":400,
        "message":"Bad REquest(type change or some minor issue but proper communication line )",
        "error":str(e)
    })
  print("successfully logged Data")
  return jsonify({
        "status_code":200,
        "message":"Logged Data Successfully"
    })



# Run the Flask app on a specific port
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=port, debug=True)