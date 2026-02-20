from flask import Flask, request
import boto3
import hashlib, base64
import os #for use with environment variables

#initial setup stuff for AWS
region = "us-east-1"
bucket = os.environ["CATCAM_BUCKET"]
prefix = "captures/cat/" #directory where captures containing identified cats are stored 
auth_table = os.environ["CATCAM_AUTH_TABLE"]

app = Flask(__name__)

s3 = boto3.client("s3", region_name=region)
dynamo = boto3.resource("dynamodb", region_name=region)
table = dynamo.Table(auth_table)

#function to check the password inputted by the user
def passwordCheck(input_pass: str) -> bool:
    #getting information from the admin item in the database
    response = table.get_item(Key={"id": "admin"})
    item = response["Item"]
    
    #getting the salt as well as the hashed password for comaprison from the database
    salt = base64.b64decode(item["salt"])
    stored_pass = base64.b64decode(item["hash"])
    
    #hashing the password inputted by the user
    key = hashlib.pbkdf2_hmac("sha256", input_pass.encode(), salt, 100_000)
    
    #comparing the two hashes
    return key == stored_pass
    
#function to get the latest capture that has detected a cat from the s3 bucket
def getLatestCapture():
    #getting the captures from the s3 bucket
    response = s3.list_objects_v2(Bucket=bucket, Prefix=prefix)
    objects = response.get("Contents", []) #getting the list of objects in the bucket
    if not objects:
        return None
    
    #getting the latest capture
    latest = max(objects, key=lambda o: o["LastModified"])
    
    #returning a url leading to the capture
    return s3.generate_presigned_url("get_object", Params={"Bucket": bucket, "Key": latest["Key"]}, ExpiresIn=300)

#actual web page stuff
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        if passwordCheck(request.form["password"]):
            url=getLatestCapture()
            if not url:
                return "No captures found"
            return f"<h2>Latest Cat Captured</h2><img src='{url}'>"
        return "Incorrect password"
    
    return """
        <h2>Cat Cam Authentication</h2>
        <form method="POST">
            <input type="password" name="password">
            <button type="submit">Login</button>
        </form>
    """

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)