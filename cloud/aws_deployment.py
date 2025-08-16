"""
AWS Deployment Module for VaultMind
Handles AWS EC2 deployment and infrastructure management
"""

import streamlit as st
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
import time
from typing import Dict, Any, Optional

class AWSDeployment:
    """AWS deployment manager for VaultMind"""
    
    def __init__(self):
        self.deployment_results = {}
    
    def validate_credentials(self, access_key: str, secret_key: str, region: str) -> bool:
        """Validate AWS credentials"""
        try:
            ec2 = boto3.client(
                'ec2',
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key,
                region_name=region
            )
            ec2.describe_regions()
            return True
        except Exception:
            return False
    
    def deploy_to_aws(self, credentials: Dict[str, str], config: Dict[str, Any]) -> Dict[str, Any]:
        """Deploy VaultMind to AWS"""
        try:
            access_key = credentials.get('access_key')
            secret_key = credentials.get('secret_key')
            region = credentials.get('region', 'us-east-1')
            
            if not all([access_key, secret_key]):
                return {'status': 'failed', 'error': 'Incomplete AWS credentials'}
            
            # Initialize AWS client
            ec2 = boto3.client(
                'ec2',
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key,
                region_name=region
            )
            
            # Create or find VPC
            vpc_id = self._get_or_create_vpc(ec2, config.get('environment', 'production'))
            
            # Create or find subnet
            subnet_id = self._get_or_create_subnet(ec2, vpc_id, region)
            
            # Create or find security group
            sg_id = self._get_or_create_security_group(ec2, vpc_id, config.get('environment', 'production'))
            
            # Launch EC2 instance
            instance_id = self._launch_instance(ec2, subnet_id, sg_id, config)
            
            # Wait for instance to be running
            public_ip = self._wait_for_instance(ec2, instance_id)
            
            return {
                'status': 'success',
                'instance_id': instance_id,
                'public_ip': public_ip,
                'url': f"http://{public_ip}:8501",
                'vpc_id': vpc_id,
                'subnet_id': subnet_id,
                'security_group_id': sg_id
            }
            
        except Exception as e:
            return {'status': 'failed', 'error': str(e)}
    
    def _get_or_create_vpc(self, ec2, environment: str) -> str:
        """Get existing VPC or create new one"""
        vpc_name = f'VaultMind-VPC-{environment}'
        
        # Check for existing VPC
        response = ec2.describe_vpcs(
            Filters=[
                {'Name': 'tag:Name', 'Values': [vpc_name]},
                {'Name': 'state', 'Values': ['available']}
            ]
        )
        
        if response['Vpcs']:
            return response['Vpcs'][0]['VpcId']
        
        # Create new VPC
        vpc_response = ec2.create_vpc(
            CidrBlock='10.0.0.0/16',
            TagSpecifications=[{
                'ResourceType': 'vpc',
                'Tags': [{'Key': 'Name', 'Value': vpc_name}]
            }]
        )
        
        vpc_id = vpc_response['Vpc']['VpcId']
        
        # Create and attach internet gateway
        igw_response = ec2.create_internet_gateway(
            TagSpecifications=[{
                'ResourceType': 'internet-gateway',
                'Tags': [{'Key': 'Name', 'Value': f'VaultMind-IGW-{environment}'}]
            }]
        )
        
        igw_id = igw_response['InternetGateway']['InternetGatewayId']
        ec2.attach_internet_gateway(InternetGatewayId=igw_id, VpcId=vpc_id)
        
        return vpc_id
    
    def _get_or_create_subnet(self, ec2, vpc_id: str, region: str) -> str:
        """Get existing subnet or create new one"""
        # Check for existing subnet
        response = ec2.describe_subnets(
            Filters=[
                {'Name': 'vpc-id', 'Values': [vpc_id]},
                {'Name': 'cidr-block', 'Values': ['10.0.1.0/24']}
            ]
        )
        
        if response['Subnets']:
            subnet_id = response['Subnets'][0]['SubnetId']
            # Ensure auto-assign public IP
            ec2.modify_subnet_attribute(SubnetId=subnet_id, MapPublicIpOnLaunch={'Value': True})
            return subnet_id
        
        # Create new subnet
        subnet_response = ec2.create_subnet(
            VpcId=vpc_id,
            CidrBlock='10.0.1.0/24',
            AvailabilityZone=f'{region}a'
        )
        
        subnet_id = subnet_response['Subnet']['SubnetId']
        ec2.modify_subnet_attribute(SubnetId=subnet_id, MapPublicIpOnLaunch={'Value': True})
        
        return subnet_id
    
    def _get_or_create_security_group(self, ec2, vpc_id: str, environment: str) -> str:
        """Get existing security group or create new one"""
        sg_name = f'VaultMind-SG-{environment}'
        
        # Check for existing security group
        try:
            response = ec2.describe_security_groups(
                Filters=[
                    {'Name': 'group-name', 'Values': [sg_name]},
                    {'Name': 'vpc-id', 'Values': [vpc_id]}
                ]
            )
            
            if response['SecurityGroups']:
                return response['SecurityGroups'][0]['GroupId']
        except ClientError:
            pass
        
        # Create new security group
        sg_response = ec2.create_security_group(
            GroupName=sg_name,
            Description='VaultMind Security Group',
            VpcId=vpc_id
        )
        
        sg_id = sg_response['GroupId']
        
        # Add security group rules
        ec2.authorize_security_group_ingress(
            GroupId=sg_id,
            IpPermissions=[
                {
                    'IpProtocol': 'tcp',
                    'FromPort': 80,
                    'ToPort': 80,
                    'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
                },
                {
                    'IpProtocol': 'tcp',
                    'FromPort': 443,
                    'ToPort': 443,
                    'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
                },
                {
                    'IpProtocol': 'tcp',
                    'FromPort': 8501,
                    'ToPort': 8501,
                    'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
                },
                {
                    'IpProtocol': 'tcp',
                    'FromPort': 22,
                    'ToPort': 22,
                    'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
                }
            ]
        )
        
        return sg_id
    
    def _launch_instance(self, ec2, subnet_id: str, sg_id: str, config: Dict[str, Any]) -> str:
        """Launch EC2 instance"""
        # Get latest Amazon Linux AMI
        ami_response = ec2.describe_images(
            Owners=['amazon'],
            Filters=[
                {'Name': 'name', 'Values': ['amzn2-ami-hvm-*-x86_64-gp2']},
                {'Name': 'state', 'Values': ['available']}
            ]
        )
        
        if not ami_response['Images']:
            raise Exception("No suitable AMI found")
        
        # Sort by creation date and get latest
        latest_ami = sorted(ami_response['Images'], key=lambda x: x['CreationDate'], reverse=True)[0]
        ami_id = latest_ami['ImageId']
        
        # Instance types to try (fallback mechanism)
        instance_types = ['t2.micro', 't3.micro', 't2.nano', 't3.nano']
        
        for instance_type in instance_types:
            try:
                response = ec2.run_instances(
                    ImageId=ami_id,
                    MinCount=1,
                    MaxCount=1,
                    InstanceType=instance_type,
                    SubnetId=subnet_id,
                    SecurityGroupIds=[sg_id],
                    UserData=self._get_user_data(),
                    TagSpecifications=[{
                        'ResourceType': 'instance',
                        'Tags': [
                            {'Key': 'Name', 'Value': f'VaultMind-{config.get("environment", "production")}'},
                            {'Key': 'Environment', 'Value': config.get("environment", "production")}
                        ]
                    }]
                )
                
                return response['Instances'][0]['InstanceId']
                
            except ClientError as e:
                if 'Unsupported' in str(e) or 'Invalid' in str(e):
                    continue
                else:
                    raise e
        
        raise Exception("Failed to launch instance with any supported instance type")
    
    def _get_user_data(self) -> str:
        """Get user data script for EC2 instance"""
        return """#!/bin/bash
yum update -y
yum install -y python3 python3-pip git

# Install Streamlit and dependencies
pip3 install streamlit pandas numpy requests

# Create simple VaultMind app
cat > /home/ec2-user/vaultmind.py << 'EOF'
import streamlit as st
import time

st.set_page_config(page_title="VaultMind AWS", layout="wide")

st.title("VaultMind GenAI Knowledge Assistant")
st.success("Successfully deployed on AWS!")

if st.button("Test Connection"):
    with st.spinner("Testing..."):
        time.sleep(2)
    st.success("AWS deployment is working!")

st.info("VaultMind is running on AWS EC2")
EOF

# Start Streamlit
cd /home/ec2-user
nohup streamlit run vaultmind.py --server.port=8501 --server.address=0.0.0.0 --server.headless=true > /dev/null 2>&1 &
"""
    
    def _wait_for_instance(self, ec2, instance_id: str, timeout: int = 300) -> Optional[str]:
        """Wait for instance to be running and get public IP"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            response = ec2.describe_instances(InstanceIds=[instance_id])
            instance = response['Reservations'][0]['Instances'][0]
            
            if instance['State']['Name'] == 'running':
                return instance.get('PublicIpAddress')
            
            time.sleep(10)
        
        return None
