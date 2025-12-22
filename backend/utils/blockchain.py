# ============================================
# BLOCKCHAIN VERIFICATION UTILITY
# ============================================

# backend/utils/blockchain.py

import requests
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

def verify_tron_transaction(tx_hash, expected_to_address, expected_amount):
    """
    Verify USDT TRC-20 transaction on TRON blockchain
    
    Args:
        tx_hash: Transaction hash
        expected_to_address: Expected recipient address
        expected_amount: Expected amount in USDT
    
    Returns:
        dict: {
            'verified': bool,
            'confirmations': int,
            'from_address': str,
            'to_address': str,
            'amount': float,
            'error': str (if any)
        }
    """
    try:
        # Use TronScan API or TronGrid
        url = f"https://apilist.tronscan.org/api/transaction-info?hash={tx_hash}"
        
        headers = {}
        if settings.TRON_API_KEY:
            headers['TRON-PRO-API-KEY'] = settings.TRON_API_KEY
        
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            return {
                'verified': False,
                'error': 'Transaction not found on blockchain'
            }
        
        data = response.json()
        
        # Check if transaction exists
        if not data or 'contractRet' not in data:
            return {
                'verified': False,
                'error': 'Invalid transaction data'
            }
        
        # Check if transaction was successful
        if data['contractRet'] != 'SUCCESS':
            return {
                'verified': False,
                'error': f"Transaction failed: {data['contractRet']}"
            }
        
        # For TRC-20 USDT transfers, check contract data
        contract_data = data.get('contractData', {})
        
        if not contract_data:
            return {
                'verified': False,
                'error': 'No contract data found'
            }
        
        # Extract transfer details
        to_address = contract_data.get('to_address', '')
        amount_sun = int(contract_data.get('amount', 0))
        amount_usdt = amount_sun / 1_000_000  # USDT has 6 decimals
        
        # Verify recipient address
        if to_address.lower() != expected_to_address.lower():
            return {
                'verified': False,
                'error': 'Recipient address mismatch',
                'to_address': to_address
            }
        
        # Verify amount (allow 1% tolerance for fees)
        amount_diff = abs(amount_usdt - expected_amount)
        if amount_diff > (expected_amount * 0.01):
            return {
                'verified': False,
                'error': f'Amount mismatch. Expected: {expected_amount}, Got: {amount_usdt}',
                'amount': amount_usdt
            }
        
        # Get confirmations
        confirmations = data.get('confirmed', False)
        confirmation_count = 1 if confirmations else 0
        
        return {
            'verified': True,
            'confirmations': confirmation_count,
            'from_address': data.get('ownerAddress', ''),
            'to_address': to_address,
            'amount': amount_usdt
        }
    
    except requests.exceptions.RequestException as e:
        logger.error(f"API request error: {str(e)}")
        return {
            'verified': False,
            'error': 'Blockchain API error'
        }
    
    except Exception as e:
        logger.error(f"Verification error: {str(e)}")
        return {
            'verified': False,
            'error': str(e)
        }


def verify_ethereum_transaction(tx_hash, expected_to_address, expected_amount):
    """
    Verify USDT ERC-20 transaction on Ethereum
    Similar implementation for Ethereum network
    """
    # TODO: Implement Ethereum verification using Web3.py
    pass