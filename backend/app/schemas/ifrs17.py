from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import date
from decimal import Decimal

class MeasurementRequest(BaseModel):
    contract_group_id: str
    period_start: date
    period_end: date
    model: Optional[str] = None
    oci_policy: Optional[str] = "OCI"
    ra_params: Optional[Dict[str, Any]] = None

class MeasurementResponse(BaseModel):
    measurement_id: str
    contract_group_id: str
    model: str
    period: str
    lrc: Optional[float] = None
    lic: Optional[float] = None
    total_liability: float
    components: Dict[str, Any]

class CSMRollforwardRequest(BaseModel):
    contract_group_id: str
    reporting_date: date
    period_start: date
    include_new_contracts: bool = False

class CSMResponse(BaseModel):
    id: str
    contract_group_id: str
    reporting_date: date
    opening_csm: float
    closing_csm: float
    interest_accretion: float
    services_provided: float
    experience_adjustment: float
    assumption_changes: float
    loss_component: float
    coverage_units_current: float
    coverage_units_remaining: float

class GroupingRequest(BaseModel):
    policy_ids: List[str]
    assessment_date: date