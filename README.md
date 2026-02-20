# Rpi Catcam

This project is an IoT system built on a Raspberry Pi Zero W that captures images at regular (15 second) intervals, uses Amazon's Rekognition service to detect if there is a cat within the captured image, and displays the latest detected cat image on a password-protected web interface as well as turning on a red/green LED depending on the latest captures detection status.

## Setup 

### Prerequisites
* Raspberry Pi with camera module enabled
* Python 3.9+
* AWS account with:
  * Rekognition enabled
  * An S3 bucket
  * A DynamoDB table with an item:
  ```
  {
    "id": "admin",
    "salt": "<base64>",
    "hash": "<base64>"
  }
  ```
* AWS credentials configured olcally on the Pi and the web server
AWS credentials are loaded using [standard AWS config](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html)

### Environment Variables
This project requires the following environment variables:
```
export CATCAM_BUCKET=your-bucket-name
export CATCAM_AUTH_TABLE=your-dynamodb-table-name
```
you can place these in a `.env` file

### Install Dependencies

```
pip install boto3 flask picamera
```
If on Raspberry Pi OS, you may need:
```
sudo apt install python3-picamera
```

### Running the Catcam (On Raspberry Pi)
```
python3 cat-cam.py
```
### Running the Web Interface
```
python3 web-interface.py
```
After running this command, open:
```
http://<server-ip>:5000
```
Log in with the admin password stored in DynamoDB to view the latest detected cat image.
