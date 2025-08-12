from datetime import date
from typing import Dict, Any, List
from decimal import Decimal

class MeasurementService:
    async def run_measurement(self, db, contract_group, cashflows, period_end, oci_policy=None, ra_params=None):
        return {
            "contract_group_id": str(contract_group.id),
            "model": "GMM",
            "total_liability": 100000.0,
            "components": {"fcf": 80000.0, "csm": 20000.0}
        }