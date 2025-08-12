import { apiClient } from './api.client'

export interface DashboardMetrics {
  totalPolicies: number
  activeClaims: number
  totalRevenue: number
  solvencyRatio: number
  newCustomers: number
  pendingApprovals: number
}

export const dashboardService = {
  async getMetrics(): Promise<any> {
    // For now, return mock data
    return {
      activePolicies: 1234,
      policiesChange: 5.2,
      premiumRevenue: 2567890,
      revenueChange: 12.5,
      claimsRatio: 65,
      claimsRatioChange: -2.3,
      csmBalance: 1500000,
      csmRelease: 125000,
      riskAdjustment: 450000,
      onerousContracts: 3,
      lossComponent: 75000
    }
  },

  async getSolvencyPosition() {
    return {
      solvencyRatio: 185,
      solvencyPercentage: 185,
      status: 'healthy',
      capitalAvailable: 5000000,
      capitalRequired: 2700000
    }
  },

  async getRecentActivities() {
    return [
      {
        id: 1,
        type: 'policy',
        description: 'New policy created',
        timestamp: new Date().toISOString()
      }
    ]
  }
}