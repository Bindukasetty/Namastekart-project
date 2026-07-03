import os
import io
import csv
import boto3
import configparser
from datetime import datetime as dt
from validation_utility import validate_records
from email_utility import send_validation_summary

# 1. Config Parsing
config = configparser.ConfigParser()
config.read("config.ini")

aws_key = config["aws"]["access_key"]
aws_secret = config["aws"]["secret_key"]
gmail_user = config["apppassword"]["user"]
gmail_password = config["apppassword"]["password"]

# 2. Variable Definitions
recipients_list = ["bindukasetty201@gmail.com", "suryakiranfub@gmail.com"]
cc_list = ["bindusarika2000@gmail.com"]

bucket_name = "sarika-py"
folder_prefix = "NamasteKart/incoming_files/"
success_prefix = "NamasteKart/success_files"
reject_prefix = "NamasteKart/rejected_files"

# 3. AWS Client Initialization
s3 = boto3.client(
    "s3",
    aws_access_key_id=aws_key,
    aws_secret_access_key=aws_secret
)

def process_s3_pipeline():
    today_prefix = f"{folder_prefix}{dt.now().strftime('%Y%m%d')}/"
    response = s3.list_objects_v2(Bucket=bucket_name, Prefix=today_prefix)

    unprocessed_files = 0
    processed_files = 0
    incoming_files = 0

    if "Contents" in response:
        for obj in response["Contents"]:
            object_key = obj["Key"]
            file_name = os.path.basename(object_key)
            
            if not file_name or not file_name.endswith(".csv"):
                continue
            
            print(f"Processing file: {file_name}")
            incoming_files += 1

            file_obj = s3.get_object(Bucket=bucket_name, Key=object_key)
            content = file_obj["Body"].read().decode("utf-8")

            reader = csv.DictReader(content.splitlines())
            input_list = [r for r in reader if any(r.values())]

            valid_records, invalid_records = validate_records(input_list)

            if valid_records:
                buffer = io.StringIO()
                writer = csv.DictWriter(buffer, fieldnames=valid_records[0].keys())
                writer.writeheader()
                writer.writerows(valid_records)

                s3.put_object(
                    Bucket=bucket_name,
                    Key=f"{success_prefix}/{dt.now().strftime('%Y%m%d')}/success_{file_name}",
                    Body=buffer.getvalue()
                )
                
                s3.copy_object(
                    Bucket=bucket_name,
                    CopySource={'Bucket': bucket_name, 'Key': object_key},
                    Key=f"{success_prefix}/{dt.now().strftime('%Y%m%d')}/{file_name}"
                )
                processed_files += 1

            if invalid_records:
                buffer = io.StringIO()
                writer = csv.DictWriter(buffer, fieldnames=invalid_records[0].keys())
                writer.writeheader()
                writer.writerows(invalid_records)

                s3.put_object(
                    Bucket=bucket_name,
                    Key=f"{reject_prefix}/{dt.now().strftime('%Y%m%d')}/errors_{file_name}",
                    Body=buffer.getvalue()
                )
                
                s3.copy_object(
                    Bucket=bucket_name,
                    CopySource={'Bucket': bucket_name, 'Key': object_key},
                    Key=f"{reject_prefix}/{dt.now().strftime('%Y%m%d')}/{file_name}"
                )
                unprocessed_files += 1

            s3.delete_object(Bucket=bucket_name, Key=object_key)
            print(f"Successfully processed and cleared incoming file: {file_name}")
                
        print(f"Unprocessed: {unprocessed_files}")
        print(f"Processed: {processed_files}")
        print(f"Incoming: {incoming_files}")
    else:
        print("No files found")

    # Pass dynamic arguments downstream
    send_validation_summary(
        gmail_user=gmail_user,
        gmail_password=gmail_password,
        recipients=recipients_list,
        cc_recipients=cc_list,
        incoming_files=incoming_files,
        processed_files=processed_files,
        unprocessed_files=unprocessed_files
    )

if __name__ == "__main__":
    process_s3_pipeline()
