# Deployment Guide

This guide covers deploying the Law Firm Chatbot to various environments.

## Deployment Options

1. **Azure Container Apps** (Recommended)
2. **Azure App Service**
3. **Azure Kubernetes Service (AKS)**
4. **Docker on Virtual Machine**

## Prerequisites

- Azure CLI installed
- Docker installed
- Azure subscription with required permissions
- Azure resources created (see azure_setup.md)

## Option 1: Azure Container Apps (Recommended)

Azure Container Apps provides a serverless container platform with automatic scaling.

### Step 1: Build and Push Docker Image

```bash
# Login to Azure Container Registry
az acr login --name your-registry-name

# Build and tag the image
docker build -t your-registry-name.azurecr.io/law-firm-chatbot:latest .

# Push the image
docker push your-registry-name.azurecr.io/law-firm-chatbot:latest
```

### Step 2: Create Container App Environment

```bash
# Create Container App environment
az containerapp env create \
  --name law-firm-chatbot-env \
  --resource-group law-firm-chatbot-rg \
  --location eastus
```

### Step 3: Deploy Container App

```bash
# Deploy the container app
az containerapp create \
  --name law-firm-chatbot-app \
  --resource-group law-firm-chatbot-rg \
  --environment law-firm-chatbot-env \
  --image your-registry-name.azurecr.io/law-firm-chatbot:latest \
  --target-port 8000 \
  --ingress external \
  --min-replicas 1 \
  --max-replicas 10 \
  --cpu 1.0 \
  --memory 2.0Gi \
  --env-vars \
    AZURE_STORAGE_ACCOUNT_NAME=secretref:storage-account-name \
    AZURE_STORAGE_ACCOUNT_KEY=secretref:storage-account-key \
    AZURE_OPENAI_ENDPOINT=secretref:openai-endpoint \
    AZURE_OPENAI_API_KEY=secretref:openai-api-key \
    AZURE_SEARCH_ENDPOINT=secretref:search-endpoint \
    AZURE_SEARCH_ADMIN_KEY=secretref:search-admin-key \
    API_KEY=secretref:api-key \
    SECRET_KEY=secretref:secret-key \
    ENVIRONMENT=production
```

### Step 4: Configure Secrets

```bash
# Add secrets to Container App
az containerapp secret set \
  --name law-firm-chatbot-app \
  --resource-group law-firm-chatbot-rg \
  --secrets \
    storage-account-name=your-storage-account \
    storage-account-key=your-storage-key \
    openai-endpoint=https://your-openai.openai.azure.com/ \
    openai-api-key=your-openai-key \
    search-endpoint=https://your-search.search.windows.net \
    search-admin-key=your-search-key \
    api-key=your-secure-api-key \
    secret-key=your-jwt-secret-key
```

## Option 2: Azure App Service

### Step 1: Create App Service Plan

```bash
# Create App Service plan
az appservice plan create \
  --name law-firm-chatbot-plan \
  --resource-group law-firm-chatbot-rg \
  --location eastus \
  --sku B1 \
  --is-linux
```

### Step 2: Create Web App

```bash
# Create web app
az webapp create \
  --name law-firm-chatbot-webapp \
  --resource-group law-firm-chatbot-rg \
  --plan law-firm-chatbot-plan \
  --deployment-container-image-name your-registry-name.azurecr.io/law-firm-chatbot:latest
```

### Step 3: Configure App Settings

```bash
# Configure app settings
az webapp config appsettings set \
  --name law-firm-chatbot-webapp \
  --resource-group law-firm-chatbot-rg \
  --settings \
    AZURE_STORAGE_ACCOUNT_NAME=your-storage-account \
    AZURE_STORAGE_ACCOUNT_KEY=your-storage-key \
    AZURE_OPENAI_ENDPOINT=https://your-openai.openai.azure.com/ \
    AZURE_OPENAI_API_KEY=your-openai-key \
    AZURE_SEARCH_ENDPOINT=https://your-search.search.windows.net \
    AZURE_SEARCH_ADMIN_KEY=your-search-key \
    API_KEY=your-secure-api-key \
    SECRET_KEY=your-jwt-secret-key \
    ENVIRONMENT=production \
    WEBSITES_PORT=8000
```

## Option 3: Azure Kubernetes Service (AKS)

### Step 1: Create AKS Cluster

```bash
# Create AKS cluster
az aks create \
  --resource-group law-firm-chatbot-rg \
  --name law-firm-chatbot-aks \
  --node-count 2 \
  --node-vm-size Standard_B2s \
  --enable-addons monitoring \
  --generate-ssh-keys

# Get credentials
az aks get-credentials \
  --resource-group law-firm-chatbot-rg \
  --name law-firm-chatbot-aks
```

### Step 2: Create Kubernetes Manifests

Create `k8s/namespace.yaml`:
```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: law-firm-chatbot
```

Create `k8s/secret.yaml`:
```yaml
apiVersion: v1
kind: Secret
metadata:
  name: chatbot-secrets
  namespace: law-firm-chatbot
type: Opaque
stringData:
  AZURE_STORAGE_ACCOUNT_NAME: "your-storage-account"
  AZURE_STORAGE_ACCOUNT_KEY: "your-storage-key"
  AZURE_OPENAI_ENDPOINT: "https://your-openai.openai.azure.com/"
  AZURE_OPENAI_API_KEY: "your-openai-key"
  AZURE_SEARCH_ENDPOINT: "https://your-search.search.windows.net"
  AZURE_SEARCH_ADMIN_KEY: "your-search-key"
  API_KEY: "your-secure-api-key"
  SECRET_KEY: "your-jwt-secret-key"
```

Create `k8s/deployment.yaml`:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: law-firm-chatbot
  namespace: law-firm-chatbot
spec:
  replicas: 2
  selector:
    matchLabels:
      app: law-firm-chatbot
  template:
    metadata:
      labels:
        app: law-firm-chatbot
    spec:
      containers:
      - name: chatbot
        image: your-registry-name.azurecr.io/law-firm-chatbot:latest
        ports:
        - containerPort: 8000
        envFrom:
        - secretRef:
            name: chatbot-secrets
        env:
        - name: ENVIRONMENT
          value: "production"
        resources:
          requests:
            memory: "1Gi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /api/v1/health/live
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /api/v1/health/ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
```

Create `k8s/service.yaml`:
```yaml
apiVersion: v1
kind: Service
metadata:
  name: law-firm-chatbot-service
  namespace: law-firm-chatbot
spec:
  selector:
    app: law-firm-chatbot
  ports:
  - port: 80
    targetPort: 8000
  type: LoadBalancer
```

### Step 3: Deploy to AKS

```bash
# Apply manifests
kubectl apply -f k8s/

# Check deployment status
kubectl get pods -n law-firm-chatbot
kubectl get service -n law-firm-chatbot
```

## CI/CD Pipeline

### GitHub Actions

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Azure

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Login to Azure
      uses: azure/login@v1
      with:
        creds: ${{ secrets.AZURE_CREDENTIALS }}
    
    - name: Login to ACR
      run: az acr login --name ${{ secrets.REGISTRY_NAME }}
    
    - name: Build and push Docker image
      run: |
        docker build -t ${{ secrets.REGISTRY_NAME }}.azurecr.io/law-firm-chatbot:${{ github.sha }} .
        docker push ${{ secrets.REGISTRY_NAME }}.azurecr.io/law-firm-chatbot:${{ github.sha }}
    
    - name: Deploy to Container App
      run: |
        az containerapp update \
          --name law-firm-chatbot-app \
          --resource-group law-firm-chatbot-rg \
          --image ${{ secrets.REGISTRY_NAME }}.azurecr.io/law-firm-chatbot:${{ github.sha }}
```

## Monitoring and Logging

### Application Insights

```bash
# Create Application Insights
az monitor app-insights component create \
  --app law-firm-chatbot-insights \
  --location eastus \
  --resource-group law-firm-chatbot-rg

# Get instrumentation key
az monitor app-insights component show \
  --app law-firm-chatbot-insights \
  --resource-group law-firm-chatbot-rg \
  --query 'instrumentationKey' \
  --output tsv
```

Add to environment variables:
```
APPLICATIONINSIGHTS_CONNECTION_STRING=your_connection_string
```

### Log Analytics

```bash
# Create Log Analytics workspace
az monitor log-analytics workspace create \
  --workspace-name law-firm-chatbot-logs \
  --resource-group law-firm-chatbot-rg \
  --location eastus
```

## Security Considerations

### Network Security

1. **Private Endpoints**: Use private endpoints for Azure services
2. **VNet Integration**: Deploy app in virtual network
3. **NSG Rules**: Configure network security group rules
4. **WAF**: Use Web Application Firewall

### Secrets Management

1. **Azure Key Vault**: Store secrets in Key Vault
2. **Managed Identity**: Use managed identity for authentication
3. **Secret Rotation**: Implement automatic secret rotation

### Example Key Vault Integration

```bash
# Create Key Vault
az keyvault create \
  --name law-firm-chatbot-kv \
  --resource-group law-firm-chatbot-rg \
  --location eastus

# Add secrets
az keyvault secret set \
  --vault-name law-firm-chatbot-kv \
  --name "StorageAccountKey" \
  --value "your-storage-key"
```

## Performance Optimization

### Scaling Configuration

```yaml
# For Container Apps
scale:
  minReplicas: 1
  maxReplicas: 10
  rules:
  - name: http-scaling
    http:
      concurrentRequests: 50
```

### Caching

1. **Redis Cache**: Implement caching for search results
2. **CDN**: Use CDN for static content
3. **Connection Pooling**: Configure database connection pooling

## Backup and Disaster Recovery

### Backup Strategy

1. **Azure Backup**: Backup blob storage
2. **Point-in-time Recovery**: Configure for databases
3. **Cross-region Replication**: Set up geo-redundancy

### Disaster Recovery

1. **Multi-region Deployment**: Deploy to multiple regions
2. **Traffic Manager**: Use for automatic failover
3. **Data Replication**: Replicate critical data

## Health Checks and Monitoring

### Health Check Endpoints

- `/api/v1/health` - Basic health
- `/api/v1/health/ready` - Readiness probe
- `/api/v1/health/live` - Liveness probe
- `/api/v1/health/detailed` - Detailed service health

### Alerts

```bash
# Create metric alert
az monitor metrics alert create \
  --name "High CPU Usage" \
  --resource-group law-firm-chatbot-rg \
  --scopes /subscriptions/{subscription}/resourceGroups/law-firm-chatbot-rg/providers/Microsoft.App/containerApps/law-firm-chatbot-app \
  --condition "avg Percentage CPU > 80" \
  --description "Alert when CPU usage is high"
```

## Troubleshooting

### Common Issues

1. **Container startup failures**: Check logs and environment variables
2. **Memory issues**: Increase memory allocation
3. **Storage access**: Verify credentials and network access
4. **Search service errors**: Check index configuration

### Debugging Commands

```bash
# Check container logs
az containerapp logs show \
  --name law-firm-chatbot-app \
  --resource-group law-firm-chatbot-rg

# Check health status
curl https://your-app-url.azurecontainerapps.io/api/v1/health

# Monitor metrics
az monitor metrics list \
  --resource law-firm-chatbot-app \
  --resource-group law-firm-chatbot-rg \
  --metric "Requests"
```
