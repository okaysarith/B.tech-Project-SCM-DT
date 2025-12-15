import React, { useState, useEffect, useRef } from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import ADT from '../services/adt';
import { 
  MOBILE_MANUFACTURING_NODES, 
  getNodeStatusColor, 
  formatMetricValue,
  getProductionKPIs 
} from '../services/mapService';
import * as signalRService from '../services/signalRService';
import '../styles/mobile-manufacturing-dashboard.scss';

const PHONE_MODELS = ['ALL', 'Flagship', 'Mid-Range', 'Budget'];

export default function MobileManufacturingDashboard() {
  const [selectedModel, setSelectedModel] = useState('ALL');
  const [selectedNode, setSelectedNode] = useState(null);
  const [telemetryData, setTelemetryData] = useState({});
  const [manufacturingKPIs, setManufacturingKPIs] = useState({
    deviceYieldRate: 0,
    componentDefectRate: 0,
    avgCycleTime: 0,
    supplyReadiness: 0
  });
  const [stageStatus, setStageStatus] = useState({});
  const [suppliers, setSuppliers] = useState([]);
  const [qualityMetrics, setQualityMetrics] = useState({});
  const [loading, setLoading] = useState(true);
  const [alerts, setAlerts] = useState([]);
  const mapRef = useRef(null);

  // Initialize dashboard data
  useEffect(() => {
    async function initDashboard() {
      try {
        const [twins, kpis, stages, supplierData, quality] = await Promise.all([
          ADT.getAllMobileManufacturingTwins(),
          ADT.getManufacturingKPIs(),
          ADT.getProductionStageStatus(),
          ADT.getSupplierStatus(),
          ADT.getQualityMetrics()
        ]);

        setTelemetryData(twins || {});
        setManufacturingKPIs(kpis || {});
        setStageStatus(stages || {});
        setSuppliers(supplierData || []);
        setQualityMetrics(quality || {});
        
        // Generate alerts based on data
        generateAlerts(kpis, supplierData);
        setLoading(false);
      } catch (error) {
        console.error('Error initializing mobile manufacturing dashboard:', error);
        setLoading(false);
      }
    }
    initDashboard();
  }, []);

  // Subscribe to real-time updates from IoT sensors
  useEffect(() => {
    const unsubscribe = signalRService.subscribe((payload) => {
      setTelemetryData(prev => {
        const updated = { ...prev };
        Object.keys(payload).forEach(nodeId => {
          if (updated[nodeId]) {
            updated[nodeId] = { ...updated[nodeId], ...payload[nodeId] };
          }
        });
        return updated;
      });

      // Update selected node if new data arrives
      if (selectedNode && payload[selectedNode]) {
        setTelemetryData(prev => ({
          ...prev,
          [selectedNode]: { ...prev[selectedNode], ...payload[selectedNode] }
        }));
      }
    });

    return () => unsubscribe && unsubscribe();
  }, [selectedNode]);

  // Generate alerts based on KPI thresholds
  const generateAlerts = (kpis, suppliers) => {
    const newAlerts = [];

    if (kpis.deviceYieldRate < 94) {
      newAlerts.push({
        id: 'yield',
        severity: 'critical',
        message: `Device yield rate is low: ${kpis.deviceYieldRate}% (Target: 96.5%)`,
        action: 'Review QC results'
      });
    }

    if (kpis.componentDefectRate > 3) {
      newAlerts.push({
        id: 'defect',
        severity: 'warning',
        message: `Component defect rate elevated: ${kpis.componentDefectRate}%`,
        action: 'Check supplier quality'
      });
    }

    suppliers?.forEach(supplier => {
      if (supplier.stock_days < 7) {
        newAlerts.push({
          id: `supplier-${supplier.supplier_id}`,
          severity: supplier.stock_days < 5 ? 'critical' : 'warning',
          message: `${supplier.supplier_id} stock low: ${supplier.stock_days} days (${supplier.component})`,
          action: 'Urgent procurement'
        });
      }
    });

    setAlerts(newAlerts);
  };

  // Handle node selection for detailed telemetry
  const handleNodeClick = (nodeId, node) => {
    setSelectedNode(nodeId);
  };

  // Get quality metrics for selected node's component
  const getComponentQuality = (nodeId) => {
    const componentMap = {
      'pcb-assembly-01': 'processor',
      'camera-module-assembly': 'camera',
      'display-integration': 'display',
      'battery-integration': 'battery'
    };
    const component = componentMap[nodeId];
    return component ? qualityMetrics[component] : null;
  };

  // Get status color for node
  const getNodeColor = (nodeId) => {
    const telemetry = telemetryData[nodeId];
    const status = getNodeStatusColor(nodeId, telemetry);
    const colorMap = { green: '#00d084', yellow: '#ffa502', red: '#ff4757', gray: '#666' };
    return colorMap[status] || '#00d084';
  };

  // Filter nodes by phone model
  const filteredNodes = Object.entries(MOBILE_MANUFACTURING_NODES).filter(([_, node]) => {
    return selectedModel === 'ALL' || node.product === 'ALL' || node.product === selectedModel;
  });

  if (loading) {
    return (
      <div className="mobile-dashboard-container">
        <div style={{ padding: '40px', textAlign: 'center', color: '#b0b0b0' }}>
          <div className="spinner"></div>
          <p style={{ marginTop: '16px' }}>Initializing mobile manufacturing dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="mobile-dashboard-container">
      {/* TOP BAR */}
      <div className="top-bar">
        <div className="top-bar-title">📱 Mobile Manufacturing Supply Chain Digital Twin</div>
        <div className="model-filter">
          <label>Filter by Phone Model:</label>
          {PHONE_MODELS.map(model => (
            <button
              key={model}
              className={`filter-button ${selectedModel === model ? 'active' : ''}`}
              onClick={() => setSelectedModel(model)}
            >
              {model}
            </button>
          ))}
        </div>
        <div className="status-indicators">
          <div className="status-item">
            <div className="status-dot normal"></div>
            <span>Normal</span>
          </div>
          <div className="status-item">
            <div className="status-dot warning"></div>
            <span>Warning ({suppliers.filter(s => s.status === 'warning').length})</span>
          </div>
          <div className="status-item">
            <div className="status-dot critical"></div>
            <span>Critical ({suppliers.filter(s => s.status === 'critical').length})</span>
          </div>
        </div>
      </div>

      {/* ALERTS PANEL */}
      {alerts.length > 0 && (
        <div className="alerts-panel">
          <div className="alerts-title">⚠️ Production Alerts ({alerts.length})</div>
          <div className="alerts-list">
            {alerts.map(alert => (
              <div key={alert.id} className={`alert-item alert-${alert.severity}`}>
                <div className="alert-message">{alert.message}</div>
                <div className="alert-action">{alert.action}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* MAIN CONTENT */}
      <div className="main-content">
        {/* LEFT: KPI CARDS */}
        <div className="kpi-sidebar">
          <div className="kpi-card">
            <div className="kpi-label">Device Yield Rate</div>
            <div className="kpi-value">{manufacturingKPIs.deviceYieldRate.toFixed(1)}</div>
            <div className="kpi-unit">%</div>
            <div className="kpi-bar">
              <div className="kpi-bar-fill" style={{ width: `${manufacturingKPIs.deviceYieldRate}%` }}></div>
            </div>
          </div>

          <div className="kpi-card">
            <div className="kpi-label">Component Defect Rate</div>
            <div className="kpi-value">{manufacturingKPIs.componentDefectRate.toFixed(1)}</div>
            <div className="kpi-unit">%</div>
            <div className="kpi-bar">
              <div className="kpi-bar-fill" style={{ width: `${Math.min(manufacturingKPIs.componentDefectRate * 10, 100)}%`, backgroundColor: '#ff4757' }}></div>
            </div>
          </div>

          <div className="kpi-card">
            <div className="kpi-label">Avg Cycle Time</div>
            <div className="kpi-value">{manufacturingKPIs.avgCycleTime.toFixed(1)}</div>
            <div className="kpi-unit">min</div>
            <div className="kpi-bar">
              <div className="kpi-bar-fill" style={{ width: `${Math.min((manufacturingKPIs.avgCycleTime / 60) * 100, 100)}%` }}></div>
            </div>
          </div>

          <div className="kpi-card">
            <div className="kpi-label">Supply Readiness</div>
            <div className="kpi-value">{manufacturingKPIs.supplyReadiness.toFixed(1)}</div>
            <div className="kpi-unit">%</div>
            <div className="kpi-bar">
              <div className="kpi-bar-fill" style={{ width: `${manufacturingKPIs.supplyReadiness}%` }}></div>
            </div>
          </div>
        </div>

        {/* CENTER: MAP + ALERTS */}
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {/* MAP */}
          <div className="map-container">
            <MapContainer
              center={[22, 100]}
              zoom={4}
              scrollWheelZoom={true}
              ref={mapRef}
              style={{ width: '100%', height: '100%' }}
            >
              <TileLayer
                url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                attribution="© OpenStreetMap © CartoDB"
              />
              {filteredNodes.map(([nodeId, node]) => (
                <CircleMarker
                  key={nodeId}
                  center={[node.lat, node.lon]}
                  radius={selectedNode === nodeId ? 16 : 12}
                  fillColor={getNodeColor(nodeId)}
                  color={getNodeColor(nodeId)}
                  weight={selectedNode === nodeId ? 3 : 2}
                  opacity={0.8}
                  fillOpacity={0.7}
                  eventHandlers={{
                    click: () => handleNodeClick(nodeId, node)
                  }}
                >
                  <Popup>{`${node.icon} ${node.name}`}</Popup>
                </CircleMarker>
              ))}
            </MapContainer>

            {/* Map Legend */}
            <div className="map-legend">
              <div className="legend-item">
                <div className="legend-dot" style={{ backgroundColor: '#00d084' }}></div>
                <span>Normal Operation</span>
              </div>
              <div className="legend-item">
                <div className="legend-dot" style={{ backgroundColor: '#ffa502' }}></div>
                <span>Warning / Threshold</span>
              </div>
              <div className="legend-item">
                <div className="legend-dot" style={{ backgroundColor: '#ff4757' }}></div>
                <span>Critical / Risk</span>
              </div>
            </div>
          </div>

          {/* SUPPLIER STATUS */}
          <div className="suppliers-panel">
            <div className="panel-header">🏭 Supplier Status</div>
            <div className="suppliers-list">
              {suppliers.slice(0, 5).map(supplier => (
                <div key={supplier.supplier_id} className={`supplier-item supplier-${supplier.status}`}>
                  <div className="supplier-name">{supplier.supplier_id}</div>
                  <div className="supplier-info">
                    <span className="component">{supplier.component}</span>
                    <span className={`stock-days stock-${supplier.stock_days < 7 ? 'critical' : 'normal'}`}>
                      {supplier.stock_days} days stock
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* RIGHT: NODE DETAILS & QUALITY METRICS */}
        <div className="details-sidebar">
          {!selectedNode ? (
            <div className="details-empty">
              <p>Click a manufacturing node to view real-time telemetry & quality metrics</p>
            </div>
          ) : (
            <div id="detailsPanel">
              <div className="details-header">
                <div className="details-title">
                  {MOBILE_MANUFACTURING_NODES[selectedNode]?.icon} {MOBILE_MANUFACTURING_NODES[selectedNode]?.name}
                </div>
                <div className="details-id">ID: {selectedNode}</div>
              </div>

              {/* TELEMETRY METRICS */}
              <div className="section">
                <div className="section-title">📊 Real-time Telemetry</div>
                <div className="details-metrics">
                  {telemetryData[selectedNode] ? (
                    Object.entries(telemetryData[selectedNode])
                      .filter(([key]) => !key.startsWith('_'))
                      .map(([key, value]) => (
                        <div key={key} className="metric-row">
                          <span className="metric-name">{key}</span>
                          <span className="metric-value">{formatMetricValue(key, value)}</span>
                        </div>
                      ))
                  ) : (
                    <div style={{ color: '#b0b0b0', fontSize: '11px' }}>No telemetry data</div>
                  )}
                </div>
              </div>

              {/* QUALITY METRICS FOR COMPONENT */}
              {getComponentQuality(selectedNode) && (
                <div className="section">
                  <div className="section-title">✓ Quality Metrics</div>
                  <div className="quality-metrics">
                    <div className="metric-row">
                      <span className="metric-name">Defect Rate</span>
                      <span className="metric-value">{getComponentQuality(selectedNode).defect_rate.toFixed(2)}%</span>
                    </div>
                    <div className="metric-row">
                      <span className="metric-name">Units Tested</span>
                      <span className="metric-value">{getComponentQuality(selectedNode).units_tested}</span>
                    </div>
                  </div>
                </div>
              )}

              {/* STAGE PRODUCTION INFO */}
              {stageStatus[selectedNode] && (
                <div className="section">
                  <div className="section-title">🏭 Production Stage</div>
                  <div className="stage-info">
                    <div className="metric-row">
                      <span className="metric-name">Units in Stage</span>
                      <span className="metric-value">{stageStatus[selectedNode].units_in_stage}</span>
                    </div>
                    <div className="metric-row">
                      <span className="metric-name">Stage Status</span>
                      <span className={`metric-value status-${stageStatus[selectedNode].status}`}>
                        {stageStatus[selectedNode].status.toUpperCase()}
                      </span>
                    </div>
                  </div>
                </div>
              )}

              {/* ACTION BUTTONS */}
              <div className="action-buttons">
                <button
                  className="action-btn"
                  onClick={() => alert(`Analyzing supply chain impact for ${selectedNode}`)}
                >
                  SUPPLY IMPACT ANALYSIS
                </button>
                <button
                  className="action-btn"
                  onClick={() => alert(`Executing production adjustment for ${selectedNode}`)}
                >
                  ADJUST PRODUCTION
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}