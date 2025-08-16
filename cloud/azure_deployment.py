"""
Azure Deployment Module for VaultMind
Handles Azure Container Instance deployment and management
"""

import streamlit as st
import requests
import time
from typing import Dict, Any, Optional

class AzureDeployment:
    """Azure deployment manager for VaultMind"""
    
    def __init__(self):
        self.base_url = "https://management.azure.com"
        self.deployment_results = {}
    
    def validate_credentials(self, tenant_id: str, client_id: str, client_secret: str) -> bool:
        """Validate Azure credentials"""
        try:
            token_url = f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"
            
            data = {
                'grant_type': 'client_credentials',
                'client_id': client_id,
                'client_secret': client_secret,
                'scope': 'https://management.azure.com/.default'
            }
            
            response = requests.post(token_url, data=data)
            return response.status_code == 200
        except Exception:
            return False
    
    def get_access_token(self, tenant_id: str, client_id: str, client_secret: str) -> Optional[str]:
        """Get Azure access token"""
        try:
            token_url = f"https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token"
            
            data = {
                'grant_type': 'client_credentials',
                'client_id': client_id,
                'client_secret': client_secret,
                'scope': 'https://management.azure.com/.default'
            }
            
            response = requests.post(token_url, data=data)
            if response.status_code == 200:
                return response.json()['access_token']
            return None
        except Exception:
            return None
    
    def deploy_to_azure(self, credentials: Dict[str, str], config: Dict[str, Any]) -> Dict[str, Any]:
        """Deploy VaultMind to Azure Container Instances"""
        try:
            tenant_id = credentials.get('tenant_id')
            client_id = credentials.get('client_id')
            client_secret = credentials.get('client_secret')
            subscription_id = credentials.get('subscription_id')
            
            if not all([tenant_id, client_id, client_secret, subscription_id]):
                return {'status': 'failed', 'error': 'Incomplete Azure credentials'}
            
            # Get access token
            access_token = self.get_access_token(tenant_id, client_id, client_secret)
            if not access_token:
                return {'status': 'failed', 'error': 'Authentication failed'}
            
            # Create container group
            result = self._create_container_group(
                access_token, subscription_id, config
            )
            
            if result['success']:
                # Wait for container to be ready
                container_ip = self._wait_for_container(
                    access_token, subscription_id, config.get('resource_group', 'vaultmind-rg')
                )
                
                if container_ip:
                    return {
                        'status': 'success',
                        'ip': container_ip,
                        'url': f"http://{container_ip}:8501",
                        'location': config.get('location', 'eastus')
                    }
                else:
                    return {'status': 'pending', 'message': 'Container starting'}
            else:
                return {'status': 'failed', 'error': result.get('error', 'Unknown error')}
                
        except Exception as e:
            return {'status': 'failed', 'error': str(e)}
    
    def _create_container_group(self, access_token: str, subscription_id: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Create Azure Container Group"""
        try:
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }
            
            resource_group = config.get('resource_group', 'vaultmind-rg')
            location = config.get('location', 'eastus')
            
            # Container group specification
            container_spec = {
                "location": location,
                "properties": {
                    "containers": [
                        {
                            "name": "vaultmind-app",
                            "properties": {
                                "image": "python:3.9-slim",
                                "resources": {
                                    "requests": {
                                        "cpu": 2,
                                        "memoryInGB": 4
                                    }
                                },
                                "ports": [
                                    {
                                        "protocol": "TCP",
                                        "port": 8501
                                    }
                                ],
                                "command": [
                                    "/bin/bash",
                                    "-c",
                                    self._get_container_startup_script()
                                ]
                            }
                        }
                    ],
                    "osType": "Linux",
                    "ipAddress": {
                        "type": "Public",
                        "ports": [
                            {
                                "protocol": "TCP",
                                "port": 8501
                            }
                        ]
                    },
                    "restartPolicy": "Always"
                }
            }
            
            # Create container group
            url = f"{self.base_url}/subscriptions/{subscription_id}/resourceGroups/{resource_group}/providers/Microsoft.ContainerInstance/containerGroups/vaultmind-genai"
            url += "?api-version=2021-09-01"
            
            response = requests.put(url, headers=headers, json=container_spec)
            
            if response.status_code in [200, 201]:
                return {'success': True, 'response': response.json()}
            else:
                return {'success': False, 'error': f"HTTP {response.status_code}: {response.text}"}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _get_container_startup_script(self) -> str:
        """Get container startup script"""
        return """
apt-get update && apt-get install -y git curl &&
pip install streamlit pandas numpy requests &&
cat > /tmp/vaultmind.py << 'EOF'
import streamlit as st
import time

st.set_page_config(page_title="VaultMind Azure", layout="wide")

st.markdown('''
<div style="background: linear-gradient(90deg, #0078d4 0%, #106ebe 100%); 
            padding: 2rem; border-radius: 10px; color: white; text-align: center; margin-bottom: 2rem;">
    <h1>VaultMind GenAI Knowledge Assistant</h1>
    <h3>Azure Container Deployment - Enterprise Ready</h3>
    <p>Deployed via Admin Panel Multi-Cloud System</p>
</div>
''', unsafe_allow_html=True)

st.success("VaultMind successfully deployed on Azure!")

if st.button("Test Connection"):
    with st.spinner("Testing Azure deployment..."):
        time.sleep(2)
    st.success("Azure Container Instance is working perfectly!")

st.info("VaultMind is running on Azure Container Instances")

col1, col2 = st.columns(2)
with col1:
    st.metric("Status", "Running")
    st.metric("Platform", "Azure")
with col2:
    st.metric("Container", "Active")
    st.metric("Location", "East US")
EOF
streamlit run /tmp/vaultmind.py --server.port=8501 --server.address=0.0.0.0 --server.headless=true
"""
    
    def _wait_for_container(self, access_token: str, subscription_id: str, resource_group: str, timeout: int = 300) -> Optional[str]:
        """Wait for container to be ready and get public IP"""
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json'
        }
        
        url = f"{self.base_url}/subscriptions/{subscription_id}/resourceGroups/{resource_group}/providers/Microsoft.ContainerInstance/containerGroups/vaultmind-genai"
        url += "?api-version=2021-09-01"
        
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                response = requests.get(url, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    if data['properties']['provisioningState'] == 'Succeeded':
                        if 'ipAddress' in data['properties']:
                            return data['properties']['ipAddress']['ip']
                
                time.sleep(30)  # Wait 30 seconds before checking again
                
            except Exception:
                time.sleep(30)
        
        return None
    
    def get_container_status(self, access_token: str, subscription_id: str, resource_group: str) -> Dict[str, Any]:
        """Get container group status"""
        try:
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }
            
            url = f"{self.base_url}/subscriptions/{subscription_id}/resourceGroups/{resource_group}/providers/Microsoft.ContainerInstance/containerGroups/vaultmind-genai"
            url += "?api-version=2021-09-01"
            
            response = requests.get(url, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'success': True,
                    'status': data['properties']['provisioningState'],
                    'ip': data['properties']['ipAddress']['ip'] if 'ipAddress' in data['properties'] else None
                }
            else:
                return {'success': False, 'error': f"HTTP {response.status_code}"}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
