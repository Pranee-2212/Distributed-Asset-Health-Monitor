from flask import Flask , jsonify , render_template

import os 

app=Flask(__name__)
from flask_cors import CORS
CORS(app)

@app.route('/')
def home():
     return  render_template("index.html")



if(__name__=="__main__"):
      app.run(host="0.0.0.0", port=5002, debug=True)