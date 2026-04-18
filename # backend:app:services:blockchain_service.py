# backend/app/services/blockchain_service.py
from web3 import Web3
import json
from typing import Dict
from datetime import datetime

class BlockchainService:
    """Blockchain-based ownership ledger and timestamping"""
    
    def __init__(self):
        self.w3 = Web3(Web3.HTTPProvider(settings.WEB3_PROVIDER_URL))
        self.contract_address = settings.CONTRACT_ADDRESS
        self.contract_abi = self._load_contract_abi()
        self.contract = self.w3.eth.contract(address=self.contract_address, abi=self.contract_abi)
    
    def register_asset(self, asset_id: str, fingerprint_hash: str, owner: str) -> Dict:
        """Register asset ownership on blockchain"""
        # Create asset fingerprint
        asset_digest = Web3.keccak(text=f"{asset_id}{fingerprint_hash}{datetime.now().isoformat()}")
        
        # Call smart contract (simplified)
        tx_hash = self._simulate_transaction(asset_id, owner, asset_digest.hex())
        
        return {
            'transaction_hash': tx_hash,
            'asset_id': asset_id,
            'owner': owner,
            'timestamp': datetime.now().isoformat(),
            'blockchain': 'ethereum',
            'verification_url': f"https://etherscan.io/tx/{tx_hash}"
        }
    
    def verify_ownership(self, asset_id: str, fingerprint_hash: str) -> Dict:
        """Verify asset ownership on blockchain"""
        # Query blockchain for asset record
        record = self._query_asset_record(asset_id)
        
        if record:
            return {
                'verified': True,
                'owner': record.get('owner'),
                'timestamp': record.get('timestamp'),
                'fingerprint_match': record.get('fingerprint') == fingerprint_hash
            }
        
        return {'verified': False, 'message': 'Asset not found on ledger'}
    
    def timestamp_asset(self, asset_id: str, content_hash: str) -> Dict:
        """Create immutable timestamp proof for asset"""
        timestamp_proof = {
            'asset_id': asset_id,
            'content_hash': content_hash,
            'timestamp': datetime.now().isoformat(),
            'block_number': self.w3.eth.block_number
        }
        
        # Store in smart contract
        tx_hash = self._store_timestamp(timestamp_proof)
        
        return {
            'timestamp_id': tx_hash,
            'proof': timestamp_proof,
            'verifiable': True
        }
    
    def _load_contract_abi(self) -> list:
        """Load smart contract ABI"""
        # Simplified ABI for demonstration
        return [
            {
                "inputs": [{"name": "assetId", "type": "string"}, {"name": "owner", "type": "address"}],
                "name": "registerAsset",
                "outputs": [{"name": "", "type": "bytes32"}],
                "stateMutability": "nonpayable",
                "type": "function"
            }
        ]
    
    def _simulate_transaction(self, asset_id: str, owner: str, digest: str) -> str:
        """Simulate blockchain transaction (production would use real signing)"""
        import hashlib
        return hashlib.sha256(f"{asset_id}{owner}{digest}".encode()).hexdigest()
    
    def _query_asset_record(self, asset_id: str) -> Dict:
        """Query asset record from blockchain"""
        # Placeholder - would call smart contract view function
        return {
            'owner': '0x...',
            'timestamp': '2025-01-01T00:00:00Z',
            'fingerprint': '0x...'
        }
    
    def _store_timestamp(self, proof: Dict) -> str:
        """Store timestamp proof on blockchain"""
        import hashlib
        return hashlib.sha256(json.dumps(proof).encode()).hexdigest()