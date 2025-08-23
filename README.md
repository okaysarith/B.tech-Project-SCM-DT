# 🏭 Supply Chain Management Digital Twin (SCM-DT)

> **B.Tech Project: Building a Digital Twin simulation of supply chain processes using Azure Digital Twins and IoT sensor data**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Azure](https://img.shields.io/badge/Azure-Digital%20Twins-0078d4.svg)](https://azure.microsoft.com/services/digital-twins/)
[![Status](https://img.shields.io/badge/Status-In%20Development-yellow.svg)]()
[![B.Tech Project](https://img.shields.io/badge/Project-B.Tech%20Final-red.svg)]()

## 📋 Table of Contents

- [🎯 Project Overview](#project-overview)
- [🏗️ Current Architecture](#current-architecture)
- [📁 Project Structure](#project-structure)
- [🔧 Current Implementation](#current-implementation)
- [📊 Digital Twin Models](#digital-twin-models)
- [📡 IoT Sensors](#iot-sensors)
- [🔄 Data Flow](#data-flow)
- [🚀 Getting Started](#getting-started)
- [📦 Installation](#installation)
- [💻 Usage](#usage)
- [🤝 Contributing](#contributing)

## 🎯 Project Overview

This B.Tech project implements a **Digital Twin for Supply Chain Management** using Azure Digital Twins. The system creates virtual representations of supply chain components and simulates real-world processes through IoT sensor data.

### 🌟 What's Currently Built?

- **Digital Twin Models**: JSON-based models for all supply chain components
- **IoT Sensor Simulation**: Python scripts simulating real sensor data
- **Azure Integration**: Functions for ingesting and processing telemetry
- **Supply Chain Network**: Complete model from raw materials to after-sales

### 🎯 Current Focus

This project is in **active development** focusing on creating a robust digital twin foundation before building advanced features like machine learning and web interfaces.

## 🏗️ Current Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   IoT Sensors   │    │  Azure Functions│    │ Azure Digital   │
│   (Simulated)   │───▶│    Ingestor     │───▶│     Twins       │
│                 │    │                 │    │                 │
│ • Temperature   │    │ • Parse Data    │    │ • Twin Models   │
│ • Production    │    │ • Validate      │    │ • Relationships │
│ • Quality       │    │ • Transform     │    │ • Properties    │
│ • Logistics     │    │ • Route         │    │ • Telemetry     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📁 Project Structure

```
B.tech-Project-SCM-DT/
├── 📂 DT models/                    # Digital Twin model definitions
│   ├── adtga-logistics-and-transporation.json
│   ├── adtga-assembly-plant.json
│   ├── adtga-Component-Manufacturing.json
│   ├── adtga-Raw-material-storage.json
│   └── ... (12+ digital twin models)
│
├── 📂 Sensors/                      # IoT sensor simulation scripts
│   ├── sensor_manger.py            # Main sensor coordinator
│   ├── cnc_machine_sensor.py       # CNC machine telemetry
│   ├── logistics_sensor.py         # Vehicle tracking simulation
│   ├── quality_check_sensor.py     # Quality metrics simulation
│   └── ... (14+ sensor simulators)
│
├── 📂 Ingestor/                     # Azure Functions data processing
│   ├── function_app.py             # Main Azure Function
│   ├── modules/                    # Processing modules
│   └── requirements.txt            # Azure dependencies
│
├── 📂 images/                       # Project documentation images
├── .gitignore                       # Git ignore rules
├── requirements.txt                 # Main project dependencies
└── README.md                        # This file
```

## 🔧 Current Implementation

### ✅ **Completed Features**

#### Digital Twin Models (12+ Models)
- **Component Manufacturing**: CNC machines, raw material storage
- **Assembly Plant**: Conveyor systems, packaging units, quality control
- **Logistics & Transportation**: Vehicle tracking, delivery management  
- **Retail & Distribution**: Store inventory, storage rooms
- **Consumer Use Phase**: Device monitoring, temperature tracking
- **After-Sales & Reverse Logistics**: Repair services, returns processing

#### IoT Sensor Simulation (14+ Sensors)
- **Production Sensors**: Assembly rate, packaging speed, defect rates
- **Environmental Monitoring**: Temperature, humidity levels
- **Logistics Tracking**: Vehicle location, fuel levels, delivery status
- **Quality Control**: Quality scores, defect counting
- **Inventory Management**: Stock levels, reorder points

#### Azure Integration
- **EventGrid Processing**: Real-time telemetry ingestion
- **Digital Twin Updates**: Automated property and relationship updates
- **Health Monitoring**: System status and chain validation
- **RESTful Queries**: Supply chain status endpoints

## 📊 Digital Twin Models

Our digital twin network models the complete supply chain:

### 🏭 Manufacturing Chain
```
Raw Material Storage → CNC Machine → Component Manufacturing
                    ↓
Assembly Plant → Conveyor → Quality Check → Packaging Unit
                    ↓
        Logistics & Transportation
                    ↓
Retail & Distribution → Storage Room → Consumer Use Phase
                    ↓
        After-Sales & Reverse Logistics
```

### 📋 Model Properties

Each digital twin model includes:
- **Telemetry**: Real-time sensor data (temperature, rates, levels)
- **Properties**: Configuration settings and thresholds
- **Relationships**: Connections to other supply chain components

**Example: Logistics Model Properties**
```json
{
  "telemetry": ["Location", "Temperature", "FuelLevel", "Humidity"],
  "properties": ["EstimatedTimeOfArrival"],
  "relationships": ["deliversOrdersTo..."]
}
```

## 📡 IoT Sensors

### 🔄 Sensor Manager
Central coordinator (`sensor_manger.py`) that runs all sensor simulations:

```python
async def run_all_sensors():
    await asyncio.gather(
        simulate_cnc_machine(),
        simulate_conveyor(),
        simulate_logistics_vehicle(),
        simulate_quality_check(),
        # ... all other sensors
    )
```

### 📊 Sample Sensor Data Types
- **Production Metrics**: Assembly rates, packaging speeds, throughput
- **Environmental Data**: Temperature, humidity, storage conditions  
- **Quality Measurements**: Defect rates, quality scores
- **Logistics Info**: GPS coordinates, fuel levels, delivery times
- **Inventory Levels**: Stock counts, reorder triggers

## 🔄 Data Flow

1. **Sensor Simulation** → Python scripts generate realistic telemetry
2. **Data Ingestion** → Azure Functions process incoming sensor data
3. **Twin Updates** → Digital Twin properties and relationships updated
4. **Chain Validation** → System ensures data consistency across the network

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Azure account (for Digital Twins service)
- Azure Functions Core Tools
- VS Code (recommended)

### Quick Setup
```bash
# Clone the repository
git clone https://github.com/okaysarith/B.tech-Project-SCM-DT.git
cd B.tech-Project-SCM-DT

# Install dependencies
pip install -r requirements.txt

# Run sensor simulation
cd Sensors
python sensor_manger.py
```

## 📦 Installation

### 1. **Local Development Setup**
```bash
# Install Python dependencies
pip install azure-digitaltwins-core
pip install azure-functions
pip install azure-iot-device
pip install python-dotenv

# Install Azure Functions Core Tools
npm install -g azure-functions-core-tools@4 --unsafe-perm true
```

### 2. **Azure Services Setup**
```bash
# Login to Azure
az login

# Create resource group
az group create --name SCM-DigitalTwin-RG --location "East US"

# Create Digital Twins instance
az dt create --dt-name YourDigitalTwinInstance --resource-group SCM-DigitalTwin-RG
```

### 3. **Environment Configuration**
Create `.env` file:
```env
# Azure Digital Twins
AZURE_DIGITAL_TWINS_URL=https://your-instance.api.eus.digitaltwins.azure.net
AZURE_CLIENT_ID=your-client-id
AZURE_CLIENT_SECRET=your-client-secret
AZURE_TENANT_ID=your-tenant-id

# IoT Hub (if using real devices)
IOT_CONNECTION_STRING=your-iot-connection-string
```

## 💻 Usage

### 🔄 **Running Sensor Simulation**
```bash
cd Sensors
python sensor_manger.py
```
This starts all 14+ sensor simulators generating realistic supply chain data.

### 🚀 **Starting Azure Functions (Local)**
```bash
cd Ingestor
func start
```
Starts the local Azure Functions runtime for testing data ingestion.

### 🔍 **Checking System Health**
```bash
curl http://localhost:7071/api/health
```
Returns status of Digital Twins connection and supply chain validation.

### 📊 **Querying Supply Chain Status**
```bash
curl http://localhost:7071/api/chain-status  
```
Gets current telemetry and status of all supply chain components.





## 🤝 Contributing

This is a B.Tech project, but contributions and suggestions are welcome!

### Development Guidelines
```bash
# Create feature branch
git checkout -b feature/your-feature-name

# Make changes and test
python -m pytest tests/  # When tests are added

# Commit with descriptive message  
git commit -m "Add sensor validation for quality control"

# Push and create PR
git push origin feature/your-feature-name
```

### Code Standards
- Follow PEP 8 for Python code
- Add docstrings for all functions
- Include error handling in sensor simulations
- Document any new digital twin models

## 📞 Support & Contact

### 👨‍🎓 **Project Team**
- **Developer**: [Sarith,Janhavi,Aditya] - B.Tech Final Year Student
- **Email**: okaysarith@github.com
- **GitHub**: [@okaysarith](https://github.com/okaysarith)

### 📚 **Academic Context**
- **Institution**: SARDAR PATEL COLLEGE OF ENGINEERING
- **Course**: B.Tech Final Year Project  
- **Domain**: Supply Chain Management + IoT + Digital Twins
- **Timeline**: 2025

### 🔗 **Resources**
- 📖 **Azure Digital Twins Docs**: [Azure Documentation](https://docs.microsoft.com/azure/digital-twins/)
- 🛠️ **Issues & Bugs**: [GitHub Issues](https://github.com/okaysarith/B.tech-Project-SCM-DT/issues)
- 💬 **Questions**: Create a GitHub Discussion

---

<div align="center">

**🏭 Building the Future of Supply Chain Management 🏭**

*A B.Tech project exploring Digital Twin technology for industrial applications*

Made with ❤️ using Azure Digital Twins, Python, and IoT

[⬆ Back to Top](#supply-chain-management-digital-twin-scm-dt)

</div>
