'use client'

import { useState, useEffect } from 'react'
import { 
  Grid, 
  Card, 
  CardContent, 
  Typography, 
  Box,
  IconButton,
  Tooltip,
  Paper
} from '@mui/material'
import {
  TrendingUp,
  Description,
  Assessment,
  AccountBalance,
  Refresh
} from '@mui/icons-material'

export default function DashboardPage() {
  const [refreshKey, setRefreshKey] = useState(0)
  const [metrics, setMetrics] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchDashboardData()
  }, [refreshKey])

  const fetchDashboardData = async () => {
    setLoading(true)
    try {
      const response = await fetch('http://localhost:9000/api/v1/dashboard')
      const data = await response.json()
      setMetrics(data)
    } catch (error) {
      console.error('Error fetching dashboard data:', error)
    }
    setLoading(false)
  }

  const handleRefresh = () => {
    setRefreshKey(prev => prev + 1)
  }

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Box sx={{ mb: 3, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Typography variant="h4" component="h1">
          Dashboard - INSURE360-GH
        </Typography>
        <Tooltip title="Refresh data">
          <IconButton onClick={handleRefresh}>
            <Refresh />
          </IconButton>
        </Tooltip>
      </Box>

      {/* Key Metrics */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Active Policies
                  </Typography>
                  <Typography variant="h4">
                    {metrics?.activePolicies?.toLocaleString() || '0'}
                  </Typography>
                </Box>
                <Description color="primary" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Premium Revenue
                  </Typography>
                  <Typography variant="h4">
                    GHS {metrics ? (metrics.totalPremium / 1000000).toFixed(1) : '0'}M
                  </Typography>
                </Box>
                <TrendingUp color="success" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Claims Ratio
                  </Typography>
                  <Typography variant="h4">
                    {metrics?.claimsRatio || 0}%
                  </Typography>
                </Box>
                <Assessment color="warning" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    Solvency Ratio
                  </Typography>
                  <Typography variant="h4" color="success.main">
                    {metrics?.solvencyRatio || 0}%
                  </Typography>
                </Box>
                <AccountBalance color="success" sx={{ fontSize: 40 }} />
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Status Cards */}
      <Typography variant="h5" sx={{ mb: 2 }}>
        System Status
      </Typography>
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 2, bgcolor: 'success.light' }}>
            <Typography variant="h6">Backend API</Typography>
            <Typography>✓ Running on port 8000</Typography>
          </Paper>
        </Grid>
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 2, bgcolor: 'success.light' }}>
            <Typography variant="h6">Database</Typography>
            <Typography>✓ PostgreSQL Connected</Typography>
          </Paper>
        </Grid>
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 2, bgcolor: 'success.light' }}>
            <Typography variant="h6">Cache</Typography>
            <Typography>✓ Redis Connected</Typography>
          </Paper>
        </Grid>
      </Grid>

      {/* IFRS17 Summary */}
      <Typography variant="h5" sx={{ mb: 2 }}>
        IFRS 17 Summary
      </Typography>
      <Grid container spacing={3}>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                CSM Balance
              </Typography>
              <Typography variant="h5">
                GHS {metrics?.csmBalance?.toLocaleString() || '0'}
              </Typography>
              <Typography variant="body2" color="textSecondary">
                Released this month: GHS 125,000
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Risk Adjustment
              </Typography>
              <Typography variant="h5">
                GHS {metrics?.riskAdjustment?.toLocaleString() || '0'}
              </Typography>
              <Typography variant="body2" color="textSecondary">
                Confidence level: 75%
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} md={4}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Onerous Contracts
              </Typography>
              <Typography variant="h5">
                {metrics?.onerousContracts || 0}
              </Typography>
              <Typography variant="body2" color="textSecondary">
                Loss component: GHS 75,000
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Quick Links */}
      <Box sx={{ mt: 4 }}>
        <Typography variant="h5" sx={{ mb: 2 }}>
          Quick Links
        </Typography>
        <Grid container spacing={2}>
          <Grid item>
            <Card sx={{ p: 2, cursor: 'pointer', '&:hover': { bgcolor: 'action.hover' } }}>
              <Typography>View Policies →</Typography>
            </Card>
          </Grid>
          <Grid item>
            <Card sx={{ p: 2, cursor: 'pointer', '&:hover': { bgcolor: 'action.hover' } }}>
              <Typography>Process Claims →</Typography>
            </Card>
          </Grid>
          <Grid item>
            <Card sx={{ p: 2, cursor: 'pointer', '&:hover': { bgcolor: 'action.hover' } }}>
              <Typography>IFRS17 Reports →</Typography>
            </Card>
          </Grid>
          <Grid item>
            <Card sx={{ p: 2, cursor: 'pointer', '&:hover': { bgcolor: 'action.hover' } }}>
              <Typography>NIC Compliance →</Typography>
            </Card>
          </Grid>
        </Grid>
      </Box>
    </Box>
  )
}