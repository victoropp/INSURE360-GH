'use client'

import { useState, useEffect } from 'react'
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  Grid,
  Paper,
  Tab,
  Tabs,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  LinearProgress,
  Divider
} from '@mui/material'
import {
  TrendingUp,
  TrendingDown,
  Assessment,
  Calculate,
  Timeline
} from '@mui/icons-material'

interface TabPanelProps {
  children?: React.ReactNode
  index: number
  value: number
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props
  return (
    <div hidden={value !== index} {...other}>
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  )
}

export default function IFRS17Page() {
  const [tabValue, setTabValue] = useState(0)
  const [csmData, setCsmData] = useState<any>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    fetchIFRS17Data()
  }, [])

  const fetchIFRS17Data = async () => {
    setLoading(true)
    try {
      const response = await fetch('http://localhost:9000/api/v1/ifrs17/csm/rollforward')
      const data = await response.json()
      setCsmData(data)
    } catch (error) {
      console.error('Error fetching IFRS17 data:', error)
    }
    setLoading(false)
  }

  const handleCalculate = async () => {
    setLoading(true)
    try {
      const response = await fetch('http://localhost:9000/api/v1/ifrs17/measurements/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          contract_group_id: 'CG-2024-001',
          reporting_date: new Date().toISOString().split('T')[0],
          calculation_type: 'GMM'
        })
      })
      
      if (response.ok) {
        fetchIFRS17Data()
      }
    } catch (error) {
      console.error('Error calculating IFRS17:', error)
    }
    setLoading(false)
  }

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Box sx={{ mb: 3, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Typography variant="h4" component="h1">
          IFRS 17 Compliance Dashboard
        </Typography>
        <Button
          variant="contained"
          startIcon={<Calculate />}
          onClick={handleCalculate}
          disabled={loading}
        >
          Run Calculations
        </Button>
      </Box>

      {loading && <LinearProgress sx={{ mb: 2 }} />}

      {/* Key Metrics */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Box display="flex" justifyContent="space-between">
                <Box>
                  <Typography color="textSecondary" gutterBottom>
                    CSM Balance
                  </Typography>
                  <Typography variant="h5">
                    GHS {csmData?.closing_balance?.toLocaleString() || '1,105,000'}
                  </Typography>
                  <Typography variant="body2" color="success.main">
                    +5.5% from last period
                  </Typography>
                </Box>
                <TrendingUp color="success" />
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
                    Risk Adjustment
                  </Typography>
                  <Typography variant="h5">
                    GHS 450,000
                  </Typography>
                  <Typography variant="body2" color="textSecondary">
                    75% confidence level
                  </Typography>
                </Box>
                <Assessment color="primary" />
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
                    Insurance Revenue
                  </Typography>
                  <Typography variant="h5">
                    GHS 500,000
                  </Typography>
                  <Typography variant="body2" color="success.main">
                    +12.5% YoY
                  </Typography>
                </Box>
                <Timeline color="info" />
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
                    Loss Component
                  </Typography>
                  <Typography variant="h5" color="error.main">
                    GHS 75,000
                  </Typography>
                  <Typography variant="body2" color="error.main">
                    3 onerous contracts
                  </Typography>
                </Box>
                <TrendingDown color="error" />
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Tabs */}
      <Paper sx={{ mb: 3 }}>
        <Tabs value={tabValue} onChange={(e, v) => setTabValue(v)}>
          <Tab label="CSM Rollforward" />
          <Tab label="Measurement Models" />
          <Tab label="Disclosures" />
          <Tab label="Transition" />
        </Tabs>

        <TabPanel value={tabValue} index={0}>
          <Typography variant="h6" gutterBottom>
            Contractual Service Margin Rollforward - Q1 2024
          </Typography>
          
          <TableContainer component={Paper} variant="outlined" sx={{ mt: 2 }}>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Component</TableCell>
                  <TableCell align="right">Amount (GHS)</TableCell>
                  <TableCell align="right">% Change</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                <TableRow>
                  <TableCell><strong>Opening Balance</strong></TableCell>
                  <TableCell align="right"><strong>1,000,000</strong></TableCell>
                  <TableCell align="right">-</TableCell>
                </TableRow>
                <TableRow>
                  <TableCell sx={{ pl: 4 }}>New Business</TableCell>
                  <TableCell align="right">150,000</TableCell>
                  <TableCell align="right" sx={{ color: 'success.main' }}>+15.0%</TableCell>
                </TableRow>
                <TableRow>
                  <TableCell sx={{ pl: 4 }}>Interest Accretion</TableCell>
                  <TableCell align="right">25,000</TableCell>
                  <TableCell align="right" sx={{ color: 'success.main' }}>+2.5%</TableCell>
                </TableRow>
                <TableRow>
                  <TableCell sx={{ pl: 4 }}>Changes in Estimates</TableCell>
                  <TableCell align="right">-20,000</TableCell>
                  <TableCell align="right" sx={{ color: 'error.main' }}>-2.0%</TableCell>
                </TableRow>
                <TableRow>
                  <TableCell sx={{ pl: 4 }}>CSM Release</TableCell>
                  <TableCell align="right">-50,000</TableCell>
                  <TableCell align="right" sx={{ color: 'error.main' }}>-5.0%</TableCell>
                </TableRow>
                <TableRow>
                  <TableCell><strong>Closing Balance</strong></TableCell>
                  <TableCell align="right"><strong>1,105,000</strong></TableCell>
                  <TableCell align="right" sx={{ color: 'success.main' }}><strong>+10.5%</strong></TableCell>
                </TableRow>
              </TableBody>
            </Table>
          </TableContainer>

          <Box sx={{ mt: 3 }}>
            <Typography variant="h6" gutterBottom>
              Coverage Units Analysis
            </Typography>
            <Grid container spacing={2}>
              <Grid item xs={12} md={6}>
                <Paper sx={{ p: 2 }}>
                  <Typography variant="subtitle2" color="textSecondary">
                    Total Coverage Units
                  </Typography>
                  <Typography variant="h4">
                    12,450
                  </Typography>
                </Paper>
              </Grid>
              <Grid item xs={12} md={6}>
                <Paper sx={{ p: 2 }}>
                  <Typography variant="subtitle2" color="textSecondary">
                    CSM per Coverage Unit
                  </Typography>
                  <Typography variant="h4">
                    GHS 88.76
                  </Typography>
                </Paper>
              </Grid>
            </Grid>
          </Box>
        </TabPanel>

        <TabPanel value={tabValue} index={1}>
          <Typography variant="h6" gutterBottom>
            Measurement Models Overview
          </Typography>
          
          <Grid container spacing={3}>
            <Grid item xs={12} md={4}>
              <Card variant="outlined">
                <CardContent>
                  <Typography variant="h6" color="primary" gutterBottom>
                    General Measurement Model (GMM)
                  </Typography>
                  <Divider sx={{ my: 1 }} />
                  <Typography variant="body2" paragraph>
                    Applied to: Long-term life insurance contracts
                  </Typography>
                  <Typography variant="body2">
                    • Fulfilment Cash Flows: GHS 2,500,000
                  </Typography>
                  <Typography variant="body2">
                    • Risk Adjustment: GHS 150,000
                  </Typography>
                  <Typography variant="body2">
                    • CSM: GHS 975,000
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            
            <Grid item xs={12} md={4}>
              <Card variant="outlined">
                <CardContent>
                  <Typography variant="h6" color="primary" gutterBottom>
                    Premium Allocation Approach (PAA)
                  </Typography>
                  <Divider sx={{ my: 1 }} />
                  <Typography variant="body2" paragraph>
                    Applied to: Short-term contracts (Motor, Property)
                  </Typography>
                  <Typography variant="body2">
                    • Liability for Remaining Coverage: GHS 850,000
                  </Typography>
                  <Typography variant="body2">
                    • Liability for Incurred Claims: GHS 450,000
                  </Typography>
                  <Typography variant="body2">
                    • Eligible Contracts: 85%
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            
            <Grid item xs={12} md={4}>
              <Card variant="outlined">
                <CardContent>
                  <Typography variant="h6" color="primary" gutterBottom>
                    Variable Fee Approach (VFA)
                  </Typography>
                  <Divider sx={{ my: 1 }} />
                  <Typography variant="body2" paragraph>
                    Applied to: Investment-linked contracts
                  </Typography>
                  <Typography variant="body2">
                    • Underlying Items: GHS 3,200,000
                  </Typography>
                  <Typography variant="body2">
                    • Variable Fee: GHS 320,000
                  </Typography>
                  <Typography variant="body2">
                    • CSM: GHS 130,000
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </TabPanel>

        <TabPanel value={tabValue} index={2}>
          <Typography variant="h6" gutterBottom>
            IFRS 17 Disclosures Status
          </Typography>
          
          <TableContainer component={Paper} variant="outlined">
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Disclosure Requirement</TableCell>
                  <TableCell>Status</TableCell>
                  <TableCell>Compliance</TableCell>
                  <TableCell>Last Updated</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                <TableRow>
                  <TableCell>Reconciliation of Insurance Contract Liabilities</TableCell>
                  <TableCell>
                    <Chip label="Complete" color="success" size="small" />
                  </TableCell>
                  <TableCell>100%</TableCell>
                  <TableCell>2024-03-15</TableCell>
                </TableRow>
                <TableRow>
                  <TableCell>Analysis of Insurance Revenue</TableCell>
                  <TableCell>
                    <Chip label="Complete" color="success" size="small" />
                  </TableCell>
                  <TableCell>100%</TableCell>
                  <TableCell>2024-03-15</TableCell>
                </TableRow>
                <TableRow>
                  <TableCell>Effect of Contracts Initially Recognized</TableCell>
                  <TableCell>
                    <Chip label="In Progress" color="warning" size="small" />
                  </TableCell>
                  <TableCell>75%</TableCell>
                  <TableCell>2024-03-10</TableCell>
                </TableRow>
                <TableRow>
                  <TableCell>CSM Rollforward Analysis</TableCell>
                  <TableCell>
                    <Chip label="Complete" color="success" size="small" />
                  </TableCell>
                  <TableCell>100%</TableCell>
                  <TableCell>2024-03-15</TableCell>
                </TableRow>
                <TableRow>
                  <TableCell>Risk Adjustment Confidence Level</TableCell>
                  <TableCell>
                    <Chip label="Complete" color="success" size="small" />
                  </TableCell>
                  <TableCell>100%</TableCell>
                  <TableCell>2024-03-14</TableCell>
                </TableRow>
              </TableBody>
            </Table>
          </TableContainer>
        </TabPanel>

        <TabPanel value={tabValue} index={3}>
          <Typography variant="h6" gutterBottom>
            Transition Approaches
          </Typography>
          
          <Grid container spacing={3}>
            <Grid item xs={12}>
              <Alert severity="info">
                Transition Date: January 1, 2023 - Full retrospective approach applied where practicable
              </Alert>
            </Grid>
            
            <Grid item xs={12} md={6}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    Approach by Product Line
                  </Typography>
                  <Table size="small">
                    <TableBody>
                      <TableRow>
                        <TableCell>Life Insurance</TableCell>
                        <TableCell>Full Retrospective</TableCell>
                      </TableRow>
                      <TableRow>
                        <TableCell>Motor Insurance</TableCell>
                        <TableCell>Modified Retrospective</TableCell>
                      </TableRow>
                      <TableRow>
                        <TableCell>Health Insurance</TableCell>
                        <TableCell>Fair Value</TableCell>
                      </TableRow>
                      <TableRow>
                        <TableCell>Property Insurance</TableCell>
                        <TableCell>Modified Retrospective</TableCell>
                      </TableRow>
                    </TableBody>
                  </Table>
                </CardContent>
              </Card>
            </Grid>
            
            <Grid item xs={12} md={6}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    Transition Adjustments
                  </Typography>
                  <Table size="small">
                    <TableBody>
                      <TableRow>
                        <TableCell>CSM at Transition</TableCell>
                        <TableCell align="right">GHS 850,000</TableCell>
                      </TableRow>
                      <TableRow>
                        <TableCell>Risk Adjustment</TableCell>
                        <TableCell align="right">GHS 125,000</TableCell>
                      </TableRow>
                      <TableRow>
                        <TableCell>Loss Component</TableCell>
                        <TableCell align="right">GHS 45,000</TableCell>
                      </TableRow>
                      <TableRow>
                        <TableCell>Total Impact on Equity</TableCell>
                        <TableCell align="right">GHS 930,000</TableCell>
                      </TableRow>
                    </TableBody>
                  </Table>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </TabPanel>
      </Paper>
    </Box>
  )
}

import Alert from '@mui/material/Alert'
import Chip from '@mui/material/Chip'