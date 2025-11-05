import os

class SimpleConfig:
    def __init__(self):
        self.adt_url = os.getenv('ADT_SERVICE_URL', 'https://supplychaindt.api.sea.digitaltwins.azure.net/')
        self.iot_hub = os.getenv('IOT_HUB_NAME', 'IoTManager')
        
    def get_devices(self):
        """Supply chain device list"""
        return [
            
            'CM44210',
            'CNC90322', 
            'RMS90636',
            'AP89125-17',
            'CV90372',
            'PU90687',
            'LT44901-22',
            'LT44901-27',
            'LT44902-01',
            'RD4465879',
            'SR90200',
            'CUP44500-01',
            'ASRL44600-01'
        ]
    
    def is_valid(self):
        """Check if config is valid"""
        return bool(self.adt_url and self.iot_hub)
