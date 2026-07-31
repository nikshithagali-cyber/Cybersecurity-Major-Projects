import boto3
from botocore.exceptions import ClientError

REGION = "us-east-1"
BUCKET_NAME = "cybersecurity-major-project-demo"

iam = boto3.client("iam")
s3 = boto3.client("s3", region_name=REGION)
ec2 = boto3.client("ec2", region_name=REGION)
cloudtrail = boto3.client("cloudtrail", region_name=REGION)


def create_iam_user():
    try:
        iam.create_user(UserName="CyberProjectUser")
        print("IAM User created.")
    except ClientError as e:
        print(e)


def create_s3_bucket():
    try:
        if REGION == "us-east-1":
            s3.create_bucket(Bucket=BUCKET_NAME)
        else:
            s3.create_bucket(
                Bucket=BUCKET_NAME,
                CreateBucketConfiguration={"LocationConstraint": REGION},
            )

        s3.put_bucket_encryption(
            Bucket=BUCKET_NAME,
            ServerSideEncryptionConfiguration={
                "Rules": [{
                    "ApplyServerSideEncryptionByDefault": {
                        "SSEAlgorithm": "AES256"
                    }
                }]
            },
        )

        print("S3 Bucket created with encryption.")
    except ClientError as e:
        print(e)


def create_security_group():
    try:
        vpc = ec2.describe_vpcs()["Vpcs"][0]["VpcId"]

        response = ec2.create_security_group(
            GroupName="CyberSecurityGroup",
            Description="Security Group for Project",
            VpcId=vpc,
        )

        sg_id = response["GroupId"]

        ec2.authorize_security_group_ingress(
            GroupId=sg_id,
            IpPermissions=[
                {
                    "IpProtocol": "tcp",
                    "FromPort": 22,
                    "ToPort": 22,
                    "IpRanges": [{"CidrIp": "0.0.0.0/0"}],
                }
            ],
        )

        print("Security Group created:", sg_id)

    except ClientError as e:
        print(e)


def create_cloudtrail():
    try:
        cloudtrail.create_trail(
            Name="CyberProjectTrail",
            S3BucketName=BUCKET_NAME,
        )

        cloudtrail.start_logging(Name="CyberProjectTrail")

        print("CloudTrail enabled.")

    except ClientError as e:
        print(e)


def main():
    print("AWS Cloud Security Automation")
    create_iam_user()
    create_s3_bucket()
    create_security_group()
    create_cloudtrail()
    print("Project Completed.")


if __name__ == "__main__":
    main()
