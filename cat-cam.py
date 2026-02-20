from time import sleep
import picamera
import boto3 #importing boto3 library to use AWS rekognition
from datetime import datetime, timezone
import os #importing os library for use in local file deletion and for environment variables

#seconds between each capture
snap_interval = 15

#setting up rekognition client
rek = boto3.client("rekognition")

#setting up s3 client
s3 = boto3.client("s3")

#defining name of s3 bucket within program
bucket_name = os.environ["CATCAM_BUCKET"]

#function to set led depending on what was detected on the last capture
def ledToggle (detected):
    with open("/dev/catled", "w") as f: #/dev/catled is a custom kernel module for Pi LED control
        f.write("1" if detected else "0") 

#function to make use of AWS rekognition service to detect if the supplied image is a cat or not
def detectCat(img_path: str, min_confidence: float = 70.0) -> bool:
    with open(img_path, "rb") as img:
        response = rek.detect_labels(
            Image={"Bytes": img.read()},
            MaxLabels=15,
            MinConfidence=min_confidence)
    return any(label["Name"] == "Cat" for label in response.get("Labels", [])) #returning true if any of the labels present are "Cat"

#function to upload captured image onto s3 bucket
def uploadCapture(lcl_path: str, detected: bool) -> str:
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ") #assigning current time in utc to timestamp variable
    prefix = "cat" if detected else "nocat" #adds prefix for use in s3 object key depending on detection result
    key = f"captures/{prefix}/{timestamp}.jpg" #creating s3 object key using variables assigned above

    #uploading file to s3 bucket
    s3.upload_file(lcl_path, bucket_name, key)
    return key

#function that will be called to delete local capture after bucket upload
def deleteLocalCapture(path: str):
    try:
        os.remove(path) #removing local file if user enters "y"
    except FileNotFoundError:
        pass

#setting camera resolution lower deliberately so that the image files will be smaller
with picamera.PiCamera() as camera:
    camera.resolution = (1024, 768)
    for filename in camera.capture_continuous('/home/pi/cat-cam/img{timestamp:%H-%M-%S-%f}.jpg'):
        print(f"captured: {filename}")

        try:
            detected = detectCat(filename) #determining whether capture contains a cat
            print("cat detected!" if detected else "no cat detected :(") #printing decision to console
            ledToggle(detected)

            print("uploading file to bucket...")
            key = uploadCapture(filename, detected)
            print("upload successful!")
            deleteLocalCapture(filename)

        except Exception as error:
            print(f"AWS error: {error}")
            ledToggle(False)

        sleep(snap_interval)