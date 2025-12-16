import random
from django.utils import timezone

class AutoTradingEngine:
    def __init__(self, bot_config):
        self.bot_config = bot_config
        self.investment = bot_config.get('investment_amount', 0)
        self.risk_level = bot_config.get('risk_level', 'MEDIUM')
        
    def get_risk_parameters(self):
        risk_params = {
            'LOW': {'max_position_size': 0.10, 'stop_loss': 0.02},
            'MEDIUM': {'max_position_size': 0.20, 'stop_loss': 0.03},
            'HIGH': {'max_position_size': 0.35, 'stop_loss': 0.05}
        }
        return risk_params.get(self.risk_level, risk_params['MEDIUM'])

