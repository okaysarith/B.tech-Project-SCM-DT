import logging
from typing import List, Dict, Tuple, Optional
from .config import SupplyChainConfig
from .digital_twin_client import SupplyChainDigitalTwinClient

class SupplyChainValidator:
    """Validate supply chain structure and integrity"""
    
    def __init__(self, config: SupplyChainConfig):
        self.config = config
        self.dt_client = None
    
    def set_digital_twin_client(self, dt_client: SupplyChainDigitalTwinClient):
        """Set the Digital Twins client for validation operations"""
        self.dt_client = dt_client
    
    async def validate_chain_structure(self) -> Tuple[bool, List[str]]:
        """Validate the complete supply chain structure"""
        validation_errors = []
        
        try:
            # Validate mappings consistency
            mapping_errors = self._validate_mappings()
            validation_errors.extend(mapping_errors)
            
            # Validate chain relationships
            relationship_errors = self._validate_relationships()
            validation_errors.extend(relationship_errors)
            
            # Validate twins exist in Digital Twins service
            if self.dt_client:
                twin_errors = await self._validate_twins_exist()
                validation_errors.extend(twin_errors)
            
            success = len(validation_errors) == 0
            return success, validation_errors
            
        except Exception as e:
            logging.error(f"Error during chain validation: {str(e)}")
            validation_errors.append(f"Validation failed: {str(e)}")
            return False, validation_errors
    
    def _validate_mappings(self) -> List[str]:
        """Validate supply chain mappings for consistency"""
        errors = []
        mappings = self.config.get_supply_chain_mappings()
        
        # Check for duplicate twin IDs
        twin_ids = [m["twin_id"] for m in mappings]
        duplicates = [tid for tid in set(twin_ids) if twin_ids.count(tid) > 1]
        if duplicates:
            errors.append(f"Duplicate twin IDs found: {duplicates}")
        
        # Check for duplicate device IDs (excluding None)
        device_ids = [m["device_id"] for m in mappings if m["device_id"]]
        device_duplicates = [did for did in set(device_ids) if device_ids.count(did) > 1]
        if device_duplicates:
            errors.append(f"Duplicate device IDs found: {device_duplicates}")
        
        # Validate model ID format
        for mapping in mappings:
            model_id = mapping["model_id"]
            if not model_id.startswith("dtmi:demo:adtga:"):
                errors.append(f"Invalid model ID format for {mapping['twin_id']}: {model_id}")
        
        # Validate chain positions are sequential
        positions = [m["chain_position"] for m in mappings]
        if positions != sorted(positions):
            errors.append("Chain positions are not properly ordered")
        
        return errors
    
    def _validate_relationships(self) -> List[str]:
        """Validate relationship structure"""
        errors = []
        relationships = self.config.get_chain_relationships()
        mappings = self.config.get_supply_chain_mappings()
        
        # Get all twin IDs
        twin_ids = {m["twin_id"] for m in mappings}
        
        # Validate that source and target twins exist in mappings
        for rel in relationships:
            source = rel["source"]
            target = rel["target"]
            
            if source not in twin_ids:
                errors.append(f"Relationship source twin not found in mappings: {source}")
            
            if target not in twin_ids:
                errors.append(f"Relationship target twin not found in mappings: {target}")
        
        # Validate chain connectivity (should form a connected graph)
        if not self._validate_chain_connectivity(relationships, twin_ids):
            errors.append("Supply chain is not properly connected")
        
        return errors
    
    def _validate_chain_connectivity(self, relationships: List[Dict], twin_ids: set) -> bool:
        """Validate that the supply chain forms a connected graph"""
        try:
            # Build adjacency list
            graph = {tid: [] for tid in twin_ids}
            for rel in relationships:
                graph[rel["source"]].append(rel["target"])
                graph[rel["target"]].append(rel["source"])  # Undirected for connectivity check
            
            # Check if all nodes are reachable from CM44210 (root)
            visited = set()
            start_node = "CM44210"
            
            if start_node not in twin_ids:
                return False
            
            self._dfs_visit(graph, start_node, visited)
            
            # All nodes should be visited
            return len(visited) == len(twin_ids)
            
        except Exception as e:
            logging.error(f"Error validating connectivity: {str(e)}")
            return False
    
    def _dfs_visit(self, graph: Dict, node: str, visited: set):
        """Depth-first search to visit connected nodes"""
        visited.add(node)
        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                self._dfs_visit(graph, neighbor, visited)
    
    async def _validate_twins_exist(self) -> List[str]:
        """Validate that twins exist in Digital Twins service"""
        errors = []
        
        if not self.dt_client or not self.dt_client.client:
            errors.append("Digital Twins client not available for twin existence validation")
            return errors
        
        mappings = self.config.get_supply_chain_mappings()
        
        for mapping in mappings:
            twin_id = mapping["twin_id"]
            try:
                self.dt_client.client.get_digital_twin(twin_id)
                logging.debug(f"Twin exists: {twin_id}")
            except Exception as e:
                errors.append(f"Twin {twin_id} not found in Digital Twins service: {str(e)}")
        
        return errors
    
    def get_chain_summary(self) -> Dict:
        """Get a summary of the supply chain configuration"""
        mappings = self.config.get_supply_chain_mappings()
        relationships = self.config.get_chain_relationships()
        
        # Count by model type
        model_counts = {}
        device_count = 0
        
        for mapping in mappings:
            model_type = mapping["model_id"].split(":")[-1].split(";")[0]
            model_counts[model_type] = model_counts.get(model_type, 0) + 1
            if mapping["device_id"]:
                device_count += 1
        
        return {
            "total_twins": len(mappings),
            "twins_with_devices": device_count,
            "total_relationships": len(relationships),
            "model_types": model_counts,
            "chain_root": self.config.chain_root_id,
            "longest_chain_position": max(m["chain_position"] for m in mappings) if mappings else 0
        }
