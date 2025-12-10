// ==================== MAP SERVICE FOR MOBILE PHONE MANUFACTURING ====================
// Location: webapp/frontend/src/services/mapService.js
// Purpose: Mobile manufacturing supply chain nodes with IoT sensor integration

export const MOBILE_MANUFACTURING_NODES = {
  // ==================== COMPONENT PROCUREMENT & STORAGE ====================
  "component-procurement": {
    name: "Component Procurement Hub",
    lat: 35.6762,
    lon: 139.6503,
    icon: "📦",
    category: "Procurement",
    metrics: ["processor_stock", "display_stock", "camera_stock", "battery_stock"],
    product: "ALL",
    country: "Japan",
    region: "Tokyo",
    description: "Central procurement for smartphone components (Processor, Display, Camera, Battery)",
    suppliers: ["TSMC", "Samsung", "Sony", "LG Chem"],
    priority: "critical"
  },

  // ==================== PCB ASSEMBLY ====================
  "pcb-assembly-01": {
    name: "PCB Assembly Line 1",
    lat: 22.3193,
    lon: 114.1694,
    icon: "⚙️",
    category: "Manufacturing",
    metrics: ["assembly_rate", "defect_count", "cycle_time"],
    product: "Flagship",
    country: "Hong Kong",
    region: "Kowloon",
    description: "Main PCB assembly for processor and supporting chips (from CNC90322 context)",
    sensors: ["assembly_plant_sensor", "quality_check_sensor"],
    priority: "high"
  },

  // ==================== CAMERA MODULE INTEGRATION ====================
  "camera-module-assembly": {
    name: "Camera Module Assembly",
    lat: 22.3193,
    lon: 114.1694,
    icon: "📷",
    category: "Manufacturing",
    metrics: ["focus_calibration", "sensor_defects", "assembly_yield"],
    product: "ALL",
    country: "Hong Kong",
    region: "Kowloon",
    description: "Camera sensor integration (Sony sensors) with optical alignment",
    sensors: ["quality_check_sensor"],
    priority: "high"
  },

  // ==================== DISPLAY & BATTERY INTEGRATION ====================
  "display-integration": {
    name: "Display Module Integration",
    lat: 22.3193,
    lon: 114.1694,
    icon: "🖥️",
    category: "Manufacturing",
    metrics: ["brightness_test", "touch_response", "integration_yield"],
    product: "ALL",
    country: "Hong Kong",
    region: "Kowloon",
    description: "AMOLED display (Samsung) integration into mainboard",
    sensors: ["quality_check_sensor"],
    priority: "high"
  },

  "battery-integration": {
    name: "Battery Integration Station",
    lat: 22.3193,
    lon: 114.1694,
    icon: "🔋",
    category: "Manufacturing",
    metrics: ["charge_test", "capacity_test", "safety_check"],
    product: "ALL",
    country: "Hong Kong",
    region: "Kowloon",
    description: "Battery pack integration with charge verification",
    sensors: ["quality_check_sensor"],
    priority: "high"
  },

  // ==================== ASSEMBLY PLANT (FINAL ASSEMBLY) ====================
  "final-assembly-plant": {
    name: "Final Assembly Plant",
    lat: 22.3193,
    lon: 114.1694,
    icon: "🏭",
    category: "Manufacturing",
    metrics: ["AssemblyRate", "assembly_throughput", "cycle_time"],
    product: "ALL",
    country: "Hong Kong",
    region: "Kowloon",
    description: "Final phone assembly combining all modules (from AP89125-17 context)",
    sensors: ["assembly_plant_sensor"],
    priority: "critical"
  },

  // ==================== QUALITY CHECK STATIONS ====================
  "qc-station-functional": {
    name: "Functional Testing Station",
    lat: 22.3193,
    lon: 114.1694,
    icon: "✓",
    category: "QC",
    metrics: ["QualityScore", "DefectCount", "test_pass_rate"],
    product: "ALL",
    country: "Hong Kong",
    region: "Kowloon",
    description: "Full functional testing: hardware, software, connectivity (from QCS90447 context)",
    sensors: ["quality_check_sensor"],
    priority: "critical"
  },

  "qc-station-cosmetic": {
    name: "Cosmetic & Packaging QC",
    lat: 22.3193,
    lon: 114.1694,
    icon: "👁️",
    category: "QC",
    metrics: ["cosmetic_defects", "packaging_quality", "visual_inspection_rate"],
    product: "ALL",
    country: "Hong Kong",
    region: "Kowloon",
    description: "Visual inspection for scratches, dents, packaging integrity",
    sensors: ["quality_check_sensor"],
    priority: "high"
  },

  // ==================== PACKAGING ====================
  "packaging-unit": {
    name: "Smart Packaging Station",
    lat: 22.3193,
    lon: 114.1694,
    icon: "📦",
    category: "Packaging",
    metrics: ["PackagingSpeed", "PackageCount", "error_rate"],
    product: "ALL",
    country: "Hong Kong",
    region: "Kowloon",
    description: "Automatic boxing with serial number verification (from PU90687 context)",
    sensors: ["packaging_unit_sensor"],
    priority: "high"
  },

  // ==================== LOGISTICS HUB (CHINA) ====================
  "logistics-hub-china": {
    name: "China Distribution Center",
    lat: 23.1291,
    lon: 113.2644,
    icon: "🚚",
    category: "Logistics",
    metrics: ["Temperature", "Humidity", "units_in_warehouse"],
    product: "ALL",
    country: "China",
    region: "Guangzhou",
    description: "Regional warehouse for APAC distribution (from LT44901-22 context)",
    sensors: ["logistics_sensor"],
    priority: "high"
  },

  "logistics-hub-asia": {
    name: "Singapore Regional Hub",
    lat: 1.3521,
    lon: 103.8198,
    icon: "🚢",
    category: "Logistics",
    metrics: ["Temperature", "Humidity", "container_tracking"],
    product: "ALL",
    country: "Singapore",
    region: "Port",
    description: "International shipping hub for Asia-Pacific region",
    sensors: ["logistics_sensor"],
    priority: "medium"
  },

  "logistics-hub-europe": {
    name: "Europe Distribution Center",
    lat: 52.5200,
    lon: 13.4050,
    icon: "🛒",
    category: "Logistics",
    metrics: ["Temperature", "Humidity", "stock_level"],
    product: "ALL",
    country: "Germany",
    region: "Berlin",
    description: "European warehouse for retail distribution",
    sensors: ["logistics_sensor"],
    priority: "medium"
  },

  // ==================== RETAIL & DISTRIBUTION ====================
  "retail-channel-apac": {
    name: "APAC Retail Channel",
    lat: 35.6762,
    lon: 139.6503,
    icon: "🛍️",
    category: "Retail",
    metrics: ["Stock_Level", "sell_through_rate", "customer_returns"],
    product: "ALL",
    country: "Japan",
    region: "Tokyo",
    description: "Retail stock & sell-through in APAC (India, Japan, Korea, etc.)",
    sensors: ["retail_distribution_sensor"],
    priority: "medium"
  },

  "retail-channel-europe": {
    name: "Europe Retail Channel",
    lat: 52.5200,
    lon: 13.4050,
    icon: "🛍️",
    category: "Retail",
    metrics: ["Stock_Level", "sell_through_rate", "customer_satisfaction"],
    product: "ALL",
    country: "Germany",
    region: "Berlin",
    description: "Retail stock in Europe & Middle East",
    sensors: ["retail_distribution_sensor"],
    priority: "medium"
  },

  "retail-channel-americas": {
    name: "Americas Retail Channel",
    lat: 37.7749,
    lon: -122.4194,
    icon: "🛍️",
    category: "Retail",
    metrics: ["Stock_Level", "promotion_effectiveness", "inventory_turnover"],
    product: "ALL",
    country: "USA",
    region: "San Francisco",
    description: "North and South America retail distribution",
    sensors: ["retail_distribution_sensor"],
    priority: "medium"
  },

  // ==================== AFTER-SALES SERVICE ====================
  "after-sales-service": {
    name: "After-Sales Service Center",
    lat: 35.6762,
    lon: 139.6503,
    icon: "🔧",
    category: "Service",
    metrics: ["Active_Repairs", "repair_time", "return_rate"],
    product: "ALL",
    country: "Japan",
    region: "Tokyo",
    description: "Warranty & repair operations (from ASRL44600-01 context)",
    sensors: ["after_sales_sensor"],
    priority: "medium"
  },

  // ==================== CONSUMER DEVICE (POST-SHIPMENT) ====================
  "consumer-device-pool": {
    name: "Consumer Device Telemetry",
    lat: 0,
    lon: 0,
    icon: "📱",
    category: "End User",
    metrics: ["Battery_Drain_Rate", "Device_Temperature", "app_crashes", "signal_strength"],
    product: "ALL",
    country: "Global",
    region: "In Use",
    description: "Aggregate telemetry from deployed devices (from CUP44500-01 context)",
    sensors: ["consumer_use_sensor"],
    priority: "medium"
  }
};

/**
 * Get node status color based on sensor telemetry
 * @param {string} nodeId - Node identifier
 * @param {Object} telemetry - Telemetry data from sensors
 * @returns {string} Color: green, yellow, or red
 */
export function getNodeStatusColor(nodeId, telemetry) {
  if (!telemetry) return 'gray';

  // Component Procurement: check stock levels
  if (nodeId === "component-procurement") {
    if (telemetry.processor_stock < 1000 || telemetry.display_stock < 800) return 'red';
    if (telemetry.processor_stock < 2000 || telemetry.display_stock < 1500) return 'yellow';
  }

  // Assembly: check defect count & cycle time
  if (nodeId.includes("assembly") || nodeId.includes("integration")) {
    if (telemetry.defect_count > 50 || telemetry.DefectCount > 50) return 'red';
    if (telemetry.defect_count > 20 || telemetry.DefectCount > 20) return 'yellow';
    if (telemetry.cycle_time > 60) return 'yellow';
  }

  // QC Stations: check quality score
  if (nodeId.includes("qc-station")) {
    if (telemetry.QualityScore < 90) return 'red';
    if (telemetry.QualityScore < 95) return 'yellow';
  }

  // Logistics: check temperature/humidity
  if (nodeId.includes("logistics")) {
    if (telemetry.Temperature > 30 || telemetry.Temperature < 15) return 'red';
    if (telemetry.Humidity > 80 || telemetry.Humidity < 30) return 'red';
    if (telemetry.Temperature > 25 || telemetry.Humidity > 70) return 'yellow';
  }

  // Retail: check stock levels
  if (nodeId.includes("retail")) {
    if (telemetry.Stock_Level < 100) return 'red';
    if (telemetry.Stock_Level < 300) return 'yellow';
  }

  // Consumer devices: check battery drain & temperature
  if (nodeId === "consumer-device-pool") {
    if (telemetry.Battery_Drain_Rate > 5 || telemetry.Device_Temperature > 50) return 'red';
    if (telemetry.Battery_Drain_Rate > 3 || telemetry.Device_Temperature > 45) return 'yellow';
  }

  return 'green'; // Default: normal
}

/**
 * Format metric value for display
 * @param {string} metricName - Metric name
 * @param {number} value - Metric value
 * @returns {string} Formatted display value
 */
export function formatMetricValue(metricName, value) {
  if (value === null || value === undefined) return 'N/A';

  if (metricName.includes('Temperature')) return `${value.toFixed(1)}°C`;
  if (metricName.includes('Humidity')) return `${value.toFixed(1)}%`;
  if (metricName.includes('Rate') || metricName.includes('Level')) return `${value.toFixed(1)}%`;
  if (metricName.includes('Count')) return `${Math.round(value)} items`;
  if (metricName.includes('Score')) return `${value.toFixed(1)}/100`;
  if (metricName.includes('stock')) return `${Math.round(value)} units`;
  if (metricName.includes('time')) return `${value.toFixed(1)} min`;

  return value.toFixed(2);
}

/**
 * Get supply chain flow for mobile manufacturing
 * @returns {Array<string>} Node IDs in production sequence
 */
export function getSupplyChainFlow() {
  return [
    'component-procurement',      // 1. Supplier network
    'pcb-assembly-01',            // 2. PCB assembly (processor + chips)
    'camera-module-assembly',     // 3. Camera integration (Sony)
    'display-integration',        // 4. Display integration (Samsung)
    'battery-integration',        // 5. Battery integration (LG Chem)
    'final-assembly-plant',       // 6. Final assembly
    'qc-station-functional',      // 7. QC - Functional test
    'qc-station-cosmetic',        // 8. QC - Visual inspection
    'packaging-unit',             // 9. Packaging & boxing
    'logistics-hub-china',        // 10. Regional warehouse
    'retail-channel-apac',        // 11. Retail distribution
    'consumer-device-pool'        // 12. In consumer use
  ];
}

/**
 * Get production KPIs description
 * @returns {Object} KPI metadata
 */
export function getProductionKPIs() {
  return {
    deviceYieldRate: {
      label: "Device Yield Rate",
      unit: "%",
      description: "Percentage of phones passing QC without defects",
      target: 96.5,
      critical_threshold: 94
    },
    componentDefectRate: {
      label: "Component Defect Rate",
      unit: "%",
      description: "Percentage of defective components detected",
      target: 2.0,
      warning_threshold: 3.0
    },
    avgCycleTime: {
      label: "Avg Cycle Time",
      unit: "min",
      description: "Average minutes per unit from assembly start to QC completion",
      target: 45,
      warning_threshold: 55
    },
    supplyReadiness: {
      label: "Supply Readiness",
      unit: "%",
      description: "Percentage of suppliers on schedule vs demand",
      target: 98.0,
      critical_threshold: 95
    }
  };
}

/**
 * Get category metadata
 * @returns {Object} Category descriptions
 */
export function getCategoryMetadata() {
  return {
    Procurement: "Supplier network & component sourcing",
    Manufacturing: "Assembly & integration operations",
    QC: "Quality assurance stations",
    Packaging: "Final boxing & labeling",
    Logistics: "Warehousing & distribution",
    Retail: "Retail partner inventory",
    Service: "Warranty & repair",
    "End User": "Deployed device telemetry"
  };
}

export default {
  MOBILE_MANUFACTURING_NODES,
  getNodeStatusColor,
  formatMetricValue,
  getSupplyChainFlow,
  getProductionKPIs,
  getCategoryMetadata
};