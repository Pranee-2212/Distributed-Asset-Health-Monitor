import os
from flask import Flask, jsonify, request ,render_template
import dotenv
import requests 
import mysql.connector
import time 

dotenv.load_dotenv()
port= os.getenv("WATCHER_PORT")
Log_port=os.getenv("LOGGER_PORT")
url=os.getenv("URL")+str(Log_port)
watch_list_status={}


def open_db_connection():
      try:
            watch_connection=mysql.connector.connect(
            host=os.getenv("HOST"),
            user=os.getenv("USER"),
            password=os.getenv("PASSWORD"),   
            database=os.getenv("WATCHER_DB")
            )
            return watch_connection
      except Exception as e:
            raise e 
      
def close_db_connection(connection):
      try:
            if connection.is_connected():
                  connection.close()
      except Exception as e:
            raise e 
# input validation function ensure that user doesnot leave the feild empty or put stupid data like negative interval or invalid url formats because some users are just plain stupid 

def validate_input(data):
     try:
          if(not data):
               raise ValueError("No Data Provided")
          else:
                  if(data.get("name") is None or data.get("url") is None or data.get("check_interval") is None):
                          raise ValueError("Missing Required Fields")
                  if(data.get("check_interval")<=0 or type(data.get("check_interval")) is not int):
                          raise ValueError("Invalid Check Interval")
                  elif(data.get("url").startswith("http://") is False and data.get("url").startswith("https://") is False):
                          raise ValueError("Invalid URL Format")
                  elif(data.get("name").strip()==""):
                          raise ValueError("Invalid Name")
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

app=Flask(__name__)

from flask_cors import CORS
CORS(app)




def contact_service_B(Log_data):
      try:
             headers={"Content-Type":"application/json"}
             response=requests.post(url+"/log_state",json=Log_data,headers=headers,timeout=5)
             print("Log data sent successfully to Service B")
      except Exception as e:
            print(f"Failed to send log data to Service B due to {str(e)}")
            raise ValueError("Failed to Connect to Service B")

# New Routes to be added  

@app.route("/add_assets",methods=["POST"])
def add_assets():
     try:
          data=request.get_json()
          validation_test=validate_input(data)
          if(validation_test.get("result") is False):
                raise ValueError("check for some mistakes or a silly issue")
          else:
                try: 
                      watch_connection=open_db_connection()
                      watch_cursor=watch_connection.cursor()
                      created_at=time.strftime("%Y%m%d%H%M%S", time.gmtime())
                      sql = "INSERT INTO assets (name, url, check_interval, created_at) VALUES (%s, %s, %s, %s)"
                      values = (data.get("name"), data.get("url"), data.get("check_interval"),created_at)
                      watch_cursor.execute(sql, values)
                      watch_connection.commit()

                      print("asset added successfully")
                      close_db_connection(watch_connection)
                      return jsonify({
                            "status_code":200,
                            "message":"ASSET IS NOW BEING MONITERED"
                      })
                except Exception as e:
                      raise e
                  
               
          # name url check_interval Created_at
     except Exception as e:
          return jsonify({
               "status_code":400,
               "message":"Bad",
               "error":str(e)
          })


def get_all_assets():
      try:
            watch_connection=open_db_connection()
            watch_cursor=watch_connection.cursor()
            query="SELECT * from assets"
            watch_cursor.execute(query )
            results=watch_cursor.fetchall()
            assets=[]
            for row in results:
                  asset={
                        "asset_id":row[0],
                        "name":row[1],
                        "url":row[2],
                        "check_interval":row[3],
                        "created_at":row[4]
                  }
                  assets.append(asset)
            close_db_connection(watch_connection)
            return assets
      except Exception as e:
            raise e
            return []
###############################################################
#####################New Routes to ping all assets#############    
##############################################################
##IT works just fienb dont you dare touch IT!!!!!!!!!!!!
@app.route("/ping_all",methods=["GET"])
def ping_all():
      assets=get_all_assets()
      if(len(assets)==0):
            return jsonify({
                  "status_code":404,
                  "message":"NO ASSETS TO PING OR MONITOR"
            })
      for asset in assets:
            start_time = time.time()
            status_code =None
            latency = None
            error_message = None
            try:
                  response = requests.get(asset.get("url"), timeout=5)
                  latency = round(time.time() - start_time)
                  status_code = response.status_code
                  print(f"Successfully pinged asset {asset.get('name')}")
            except Exception as e:
                  latency = int((time.time() - start_time)*1000)
                  # If requests throws, status_code is None, but we log anyway
                  status_code = 400  # Use 0 or a custom code to indicate failure
                  error_message = str(e)
                  print(f"Failed to ping asset {asset.get('name')}: {error_message}")
            log_data = {
                  "asset_id": asset.get("asset_id"),
                  "status_code":int(status_code),
                  "latency_ms": max(0,latency),
                  "timestamp": time.strftime("%Y%m%d%H%M%S", time.gmtime())
            }
            watch_list_status[log_data["asset_id"]]=log_data
            # Optionally include error_message in log_data if Service B supports it
            if error_message:
                  log_data["error_message"] = error_message
            try:
                  contact_service_B(log_data)
            except Exception as log_err:
                  print(f"Failed to send log data to Service B: {log_err}")
      return jsonify({
            "status_code": 200,
            "message": "Successfully pinged ALL assets (including failures)"
      })

# load all assets and url make a loop iterate through each item and store the response in a dictionary  use that dictionary to update the status of each assest and log the response to the using service B 

# things to do 
# stable communication between services and handle exceptions 
#implement frontend if possible (maake it look good pleas make it good dont be lazy and repeat the same thing you did earlier )
      
########################################################
#####################New Routes to be added#############    
########################################################
@app.route("/remove_asset",methods=["POST"])
def remove_asset():
     try:
          watch_connection=open_db_connection()
          watch_cursor=watch_connection.cursor()
          #get the integer form the route parameter asset_id
          asset_id=request.get_json().get("asset_id")
          delete_query=f"DELETE FROM assets WHERE id={asset_id}"
          watch_cursor.execute(delete_query)
          watch_connection.commit()
          #also remove that same item from watch_list_status if it exists
          if asset_id in watch_list_status.keys():
                  del watch_list_status[asset_id]
          close_db_connection(watch_connection)
          return jsonify({
                "status_code":200,
                "message":"ASSET REMOVED SUCCESSFULLY"
          })
     except Exception as e:
           return jsonify({
                 "error":str(e),
                "status_code":400,
                "message":"Bad"
           })

@app.route('/')
def home():
      return {"message": "Welcome to the Watch Service"}


@app.route('/get_assets_status',methods=["GET"])
def get_assets_status():
      try:
            assets=get_all_assets()
            #add the latest status from watch_list_status to each asset
            for asset in assets:
                  asset_id=asset.get("asset_id")
                  if asset_id in watch_list_status.keys():
                        asset['status']=watch_list_status[asset_id].get("status_code")
            return jsonify(assets)

      
      except Exception as e:
            raise ValueError("failed to fetch assets")



if(__name__=="__main__"):
      app.run(host="0.0.0.0", port=port, debug=True)