from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from decimal import Decimal
from datetime import datetime, timedelta

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_herm_bot(request):
    """
    Create Herm_trades AI bot
    Inputs: duration_weeks, risk_level, investment_amount
    """
    try:
        user = request.user
        data = request.data
        
        duration_weeks = int(data.get('duration_weeks', 4))
        risk_level = data.get('risk_level', 'MEDIUM').upper()
        investment_amount = Decimal(str(data.get('investment_amount', 1000)))
        
        if risk_level not in ['LOW', 'MEDIUM', 'HIGH']:
            return Response({
                'error': 'risk_level must be LOW, MEDIUM, or HIGH'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if investment_amount > user.balance:
            return Response({
                'error': f'Insufficient balance. Available: ${user.balance}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if investment_amount < 100:
            return Response({
                'error': 'Minimum investment is $100'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        risk_config = {
            'LOW': {
                'expected_monthly_return': 2.5,
                'stocks': ['AAPL', 'MSFT', 'JNJ', 'PG', 'KO'],
                'stop_loss': 5,
                'take_profit': 8
            },
            'MEDIUM': {
                'expected_monthly_return': 5.0,
                'stocks': ['AAPL', 'GOOGL', 'NVDA', 'TSLA', 'AMD'],
                'stop_loss': 8,
                'take_profit': 12
            },
            'HIGH': {
                'expected_monthly_return': 10.0,
                'stocks': ['NVDA', 'TSLA', 'AMD', 'COIN', 'PLTR'],
                'stop_loss': 12,
                'take_profit': 20
            }
        }
        
        config = risk_config[risk_level]
        expected_monthly_return = config['expected_monthly_return']
        expected_return_pct = expected_monthly_return * (duration_weeks / 4)
        expected_profit = investment_amount * Decimal(str(expected_return_pct / 100))
        expected_final_amount = investment_amount + expected_profit
        end_date = datetime.now() + timedelta(weeks=duration_weeks)
        
        user.balance -= investment_amount
        user.save()
        
        return Response({
            'message': 'Herm_trades bot created successfully',
            'bot_name': f"Herm_{risk_level}_{duration_weeks}w",
            'investment': float(investment_amount),
            'duration_weeks': duration_weeks,
            'end_date': end_date.strftime('%Y-%m-%d'),
            'risk_level': risk_level,
            'expected_return_percentage': float(expected_return_pct),
            'expected_profit': float(expected_profit),
            'expected_final_amount': float(expected_final_amount),
            'stocks_watchlist': config['stocks'],
            'risk_settings': {
                'stop_loss': f"{config['stop_loss']}%",
                'take_profit': f"{config['take_profit']}%"
            },
            'status': 'ACTIVE'
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_herm_calculator(request):
    """Calculate expected returns for different scenarios"""
    try:
        duration_weeks = int(request.GET.get('duration_weeks', 4))
        risk_level = request.GET.get('risk_level', 'MEDIUM').upper()
        investment_amount = float(request.GET.get('investment_amount', 1000))
        
        risk_config = {
            'LOW': 2.5,
            'MEDIUM': 5.0,
            'HIGH': 10.0
        }
        
        if risk_level not in risk_config:
            risk_level = 'MEDIUM'
        
        expected_monthly_return = risk_config[risk_level]
        expected_return_pct = expected_monthly_return * (duration_weeks / 4)
        expected_profit = investment_amount * (expected_return_pct / 100)
        expected_final_amount = investment_amount + expected_profit
        
        return Response({
            'investment': investment_amount,
            'duration_weeks': duration_weeks,
            'risk_level': risk_level,
            'expected_return_percentage': expected_return_pct,
            'expected_profit': expected_profit,
            'expected_final_amount': expected_final_amount
        })
        
    except Exception as e:
        return Response({
            'error': str(e)
        }, status=status.HTTP_400_BAD_REQUEST)
