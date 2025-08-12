'use client'

import { useState, useEffect } from 'react'
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  Button,
  Alert,
  LinearProgress,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  MenuItem,
  Tabs,
  Tab,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Divider
} from '@mui/material'
import {
  Dashboard,
  TrendingUp,
  Security,
  Assessment,
  AccountBalance,
  Policy,
  Assignment,
  Payment,
  Analytics,
  Speed,
  CheckCircle,
  Warning,
  Error,
  ExpandMore,
  Refresh,
  PlayArrow,
  Stop,
  Settings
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

interface SystemStatus {
  platform: string
  version: string
  status: string
  components: Record<string, string>
  timestamp: string
}

interface DashboardData {
  summary: {
    total_policies: number
    total_claims: number
    total_premium_ghs: number
    active_contract_groups: number
    ifrs17_measurements: number
  }
  ifrs17: {
    total_csm_balance: number
    total_risk_adjustment: number
    insurance_revenue_ytd: number
  }
  solvency: {
    solvency_ratio: number
    status: string
    available_capital: number
    required_capital: number
  }
  operational: {
    quotes_today: number
    policies_bound_today: number
    claims_reported_today: number
    claims_settled_today: number
    fraud_alerts: number
    system_uptime: string
  }
}

export default function IntegratedPlatformPage() {
  const [tabValue, setTabValue] = useState(0)
  const [loading, setLoading] = useState(false)
  const [systemStatus, setSystemStatus] = useState<SystemStatus | null>(null)
  const [dashboardData, setDashboardData] = useState<DashboardData | null>(null)
  const [trialBalance, setTrialBalance] = useState<any>(null)
  const [journalEntries, setJournalEntries] = useState<any[]>([])
  
  // Dialog states
  const [quoteDialog, setQuoteDialog] = useState(false)
  const [claimDialog, setClaimDialog] = useState(false)
  const [businessCycleDialog, setBusinessCycleDialog] = useState(false)
  
  // Form states
  const [quoteForm, setQuoteForm] = useState({
    product_id: 'MOTOR_COMP_001',
    sum_assured: '75000',
    customer_name: 'John Doe',
    age: '35',
    gender: 'male',
    location: 'accra'
  })
  
  const [claimForm, setClaimForm] = useState({
    policy_id: 'DEMO_POLICY',
    description: 'Motor vehicle accident',
    estimated_amount: '15000',
    location: 'Accra'
  })
  
  const [businessCycleForm, setBusinessCycleForm] = useState({
    product_id: 'MOTOR_COMP_001',
    customer_name: 'Demo Customer',
    sum_assured: '75000',
    age: '35',
    gender: 'male',
    location: 'accra'
  })

  const [results, setResults] = useState<any>(null)

  useEffect(() => {
    fetchSystemStatus()
    fetchDashboardData()
  }, [])

  const fetchSystemStatus = async () => {
    try {
      const response = await fetch('http://localhost:9000/')
      if (response.ok) {
        const data = await response.json()
        setSystemStatus(data)
      }
    } catch (error) {
      console.error('Error fetching system status:', error)
    }
  }

  const fetchDashboardData = async () => {
    try {
      const response = await fetch('http://localhost:9000/api/v1/dashboard/comprehensive')
      if (response.ok) {
        const data = await response.json()
        setDashboardData(data)
      }
    } catch (error) {
      console.error('Error fetching dashboard data:', error)
    }
  }

  const fetchTrialBalance = async () => {
    setLoading(true)
    try {
      const response = await fetch('http://localhost:9000/api/v1/subledger/trial-balance')
      if (response.ok) {
        const data = await response.json()
        setTrialBalance(data)
      }
    } catch (error) {
      console.error('Error fetching trial balance:', error)
    }
    setLoading(false)
  }

  const fetchJournalEntries = async () => {
    setLoading(true)
    try {
      const response = await fetch('http://localhost:9000/api/v1/subledger/journal-entries')
      if (response.ok) {
        const data = await response.json()
        setJournalEntries(data.journal_entries || [])
      }
    } catch (error) {
      console.error('Error fetching journal entries:', error)
    }
    setLoading(false)
  }

  const processCompleteBusinessCycle = async () => {
    setLoading(true)
    try {
      const response = await fetch('http://localhost:9000/api/v1/business-cycle/complete', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          product_id: businessCycleForm.product_id,
          customer_name: businessCycleForm.customer_name,
          sum_assured: parseInt(businessCycleForm.sum_assured),
          risk_characteristics: {
            age: parseInt(businessCycleForm.age),
            gender: businessCycleForm.gender,
            location: businessCycleForm.location
          }
        })
      })
      
      if (response.ok) {
        const data = await response.json()
        setResults(data)
        setBusinessCycleDialog(false)
        // Refresh dashboard
        fetchDashboardData()
      }
    } catch (error) {
      console.error('Error processing business cycle:', error)
    }
    setLoading(false)
  }

  const generateQuote = async () => {
    setLoading(true)
    try {
      const response = await fetch('http://localhost:9000/api/v1/quotes/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          product_id: quoteForm.product_id,
          sum_assured: parseInt(quoteForm.sum_assured),
          risk_characteristics: {
            age: parseInt(quoteForm.age),
            gender: quoteForm.gender,
            location: quoteForm.location
          }
        })
      })
      
      if (response.ok) {
        const data = await response.json()
        setResults({ quote: data })
        setQuoteDialog(false)
      }
    } catch (error) {
      console.error('Error generating quote:', error)
    }
    setLoading(false)
  }

  const reportClaim = async () => {
    setLoading(true)
    try {
      const response = await fetch('http://localhost:9000/api/v1/claims/report', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(claimForm)
      })
      
      if (response.ok) {
        const data = await response.json()
        setResults({ claim: data })
        setClaimDialog(false)
      }
    } catch (error) {
      console.error('Error reporting claim:', error)
    }
    setLoading(false)
  }

  const calculateSolvency = async () => {
    setLoading(true)
    try {
      const response = await fetch('http://localhost:9000/api/v1/solvency/calculate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          insurance_type: 'non_life',
          gross_premiums_written: 45000000
        })
      })
      
      if (response.ok) {
        const data = await response.json()
        setResults({ solvency: data })
      }
    } catch (error) {
      console.error('Error calculating solvency:', error)
    }
    setLoading(false)
  }

  const runIFRS17Measurement = async () => {
    setLoading(true)
    try {
      const response = await fetch('http://localhost:9000/api/v1/ifrs17/measure', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          contract_count: 50
        })
      })
      
      if (response.ok) {
        const data = await response.json()
        setResults({ ifrs17: data })
      }
    } catch (error) {
      console.error('Error running IFRS17 measurement:', error)
    }
    setLoading(false)
  }

  const getStatusColor = (status: string) => {
    if (status.includes('operational')) return 'success'
    if (status.includes('warning')) return 'warning'
    if (status.includes('error')) return 'error'
    return 'default'
  }

  const getStatusIcon = (status: string) => {
    if (status.includes('operational')) return <CheckCircle />
    if (status.includes('warning')) return <Warning />
    if (status.includes('error')) return <Error />
    return <Settings />
  }

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h4" component="h1">
          INSURE360-GH Integrated Platform
        </Typography>
        <Button
          variant="outlined"
          startIcon={<Refresh />}
          onClick={() => {
            fetchSystemStatus()
            fetchDashboardData()
          }}
          disabled={loading}
        >
          Refresh
        </Button>
      </Box>

      {loading && <LinearProgress sx={{ mb: 2 }} />}

      {systemStatus && (
        <Alert severity="success" sx={{ mb: 3 }}>
          🚀 Platform Status: {systemStatus.status.toUpperCase()} | Version: {systemStatus.version} | 
          All Core Engines: Operational ✅
        </Alert>
      )}

      {/* Quick Action Buttons */}
      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={6} md={2}>
          <Button
            variant="contained"
            color="primary"
            fullWidth
            startIcon={<PlayArrow />}
            onClick={() => setBusinessCycleDialog(true)}
          >
            Complete Business Cycle
          </Button>
        </Grid>
        <Grid item xs={6} md={2}>
          <Button
            variant="outlined"
            color="primary"
            fullWidth
            startIcon={<Policy />}
            onClick={() => setQuoteDialog(true)}
          >
            Generate Quote
          </Button>
        </Grid>
        <Grid item xs={6} md={2}>
          <Button
            variant="outlined"
            color="warning"
            fullWidth
            startIcon={<Assignment />}
            onClick={() => setClaimDialog(true)}
          >
            Report Claim
          </Button>
        </Grid>
        <Grid item xs={6} md={2}>
          <Button
            variant="outlined"
            color="success"
            fullWidth
            startIcon={<Analytics />}
            onClick={runIFRS17Measurement}
          >
            IFRS17 Measurement
          </Button>
        </Grid>
        <Grid item xs={6} md={2}>
          <Button
            variant="outlined"
            color="info"
            fullWidth
            startIcon={<Security />}
            onClick={calculateSolvency}
          >
            Solvency Check
          </Button>
        </Grid>
        <Grid item xs={6} md={2}>
          <Button
            variant="outlined"
            color="secondary"
            fullWidth
            startIcon={<AccountBalance />}
            onClick={fetchTrialBalance}
          >
            Trial Balance
          </Button>
        </Grid>
      </Grid>

      {/* System Status Cards */}
      {systemStatus && (
        <Grid container spacing={2} sx={{ mb: 3 }}>
          {Object.entries(systemStatus.components).map(([component, status]) => (
            <Grid item xs={12} sm={6} md={2} key={component}>
              <Card>
                <CardContent sx={{ textAlign: 'center', p: 2 }}>
                  <Box sx={{ mb: 1 }}>
                    {getStatusIcon(status)}
                  </Box>
                  <Typography variant="caption" sx={{ textTransform: 'capitalize' }}>
                    {component.replace('_', ' ')}
                  </Typography>
                  <br />
                  <Chip 
                    label={status.replace('✅ ', '')}
                    color={getStatusColor(status)}
                    size="small"
                  />
                </CardContent>
              </Card>
            </Grid>
          ))}
        </Grid>
      )}

      {/* Dashboard KPIs */}
      {dashboardData && (
        <Grid container spacing={3} sx={{ mb: 3 }}>
          <Grid item xs={12} md={3}>
            <Card>
              <CardContent>
                <Typography color="textSecondary" gutterBottom>Total Premium</Typography>
                <Typography variant="h4" color="primary">
                  GHS {dashboardData.summary.total_premium_ghs.toLocaleString()}
                </Typography>
                <Typography variant="body2">
                  {dashboardData.summary.total_policies} Active Policies
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          
          <Grid item xs={12} md={3}>
            <Card>
              <CardContent>
                <Typography color="textSecondary" gutterBottom>Solvency Ratio</Typography>
                <Typography variant="h4" color={
                  dashboardData.solvency.solvency_ratio >= 150 ? 'success.main' : 
                  dashboardData.solvency.solvency_ratio >= 120 ? 'warning.main' : 'error.main'
                }>
                  {dashboardData.solvency.solvency_ratio.toFixed(1)}%
                </Typography>
                <Typography variant="body2" sx={{ textTransform: 'capitalize' }}>
                  {dashboardData.solvency.status.replace('_', ' ')}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          
          <Grid item xs={12} md={3}>
            <Card>
              <CardContent>
                <Typography color="textSecondary" gutterBottom>CSM Balance</Typography>
                <Typography variant="h4" color="success.main">
                  GHS {dashboardData.ifrs17.total_csm_balance.toLocaleString()}
                </Typography>
                <Typography variant="body2">
                  Future Profits (IFRS17)
                </Typography>
              </CardContent>
            </Card>
          </Grid>
          
          <Grid item xs={12} md={3}>
            <Card>
              <CardContent>
                <Typography color="textSecondary" gutterBottom>System Health</Typography>
                <Typography variant="h4" color="info.main">
                  {dashboardData.operational.system_uptime}
                </Typography>
                <Typography variant="body2">
                  {dashboardData.operational.fraud_alerts} Fraud Alerts Today
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      {/* Results Display */}
      {results && (
        <Accordion sx={{ mb: 3 }}>
          <AccordionSummary expandIcon={<ExpandMore />}>
            <Typography variant="h6">🎯 Latest Operation Results</Typography>
          </AccordionSummary>
          <AccordionDetails>
            <pre style={{ 
              backgroundColor: '#f5f5f5', 
              padding: '16px', 
              borderRadius: '4px',
              overflow: 'auto',
              fontSize: '12px',
              maxHeight: '400px'
            }}>
              {JSON.stringify(results, null, 2)}
            </pre>
          </AccordionDetails>
        </Accordion>
      )}

      {/* Detailed Tabs */}
      <Paper sx={{ width: '100%' }}>
        <Tabs 
          value={tabValue} 
          onChange={(e, v) => setTabValue(v)}
          variant="scrollable"
          scrollButtons="auto"
        >
          <Tab label="Operational Metrics" />
          <Tab label="IFRS17 & Subledger" />
          <Tab label="Solvency & Risk" />
          <Tab label="System Diagnostics" />
        </Tabs>

        <TabPanel value={tabValue} index={0}>
          <Typography variant="h6" gutterBottom>Daily Operational Metrics</Typography>
          
          {dashboardData && (
            <Grid container spacing={3}>
              <Grid item xs={12} md={6}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>Today's Activity</Typography>
                    <List>
                      <ListItem>
                        <ListItemIcon><Policy /></ListItemIcon>
                        <ListItemText 
                          primary="Quotes Generated" 
                          secondary={`${dashboardData.operational.quotes_today} quotes`}
                        />
                      </ListItem>
                      <ListItem>
                        <ListItemIcon><CheckCircle /></ListItemIcon>
                        <ListItemText 
                          primary="Policies Bound" 
                          secondary={`${dashboardData.operational.policies_bound_today} policies`}
                        />
                      </ListItem>
                      <ListItem>
                        <ListItemIcon><Assignment /></ListItemIcon>
                        <ListItemText 
                          primary="Claims Reported" 
                          secondary={`${dashboardData.operational.claims_reported_today} claims`}
                        />
                      </ListItem>
                      <ListItem>
                        <ListItemIcon><Payment /></ListItemIcon>
                        <ListItemText 
                          primary="Claims Settled" 
                          secondary={`${dashboardData.operational.claims_settled_today} claims`}
                        />
                      </ListItem>
                    </List>
                  </CardContent>
                </Card>
              </Grid>
              
              <Grid item xs={12} md={6}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>Portfolio Summary</Typography>
                    <List>
                      <ListItem>
                        <ListItemText 
                          primary="Active Policies" 
                          secondary={`${dashboardData.summary.total_policies} policies in force`}
                        />
                      </ListItem>
                      <ListItem>
                        <ListItemText 
                          primary="Claims Outstanding" 
                          secondary={`${dashboardData.summary.total_claims} active claims`}
                        />
                      </ListItem>
                      <ListItem>
                        <ListItemText 
                          primary="Contract Groups (IFRS17)" 
                          secondary={`${dashboardData.summary.active_contract_groups} groups`}
                        />
                      </ListItem>
                      <ListItem>
                        <ListItemText 
                          primary="IFRS17 Measurements" 
                          secondary={`${dashboardData.summary.ifrs17_measurements} measurements`}
                        />
                      </ListItem>
                    </List>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          )}
        </TabPanel>

        <TabPanel value={tabValue} index={1}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
            <Typography variant="h6">IFRS17 & General Ledger</Typography>
            <Button onClick={fetchJournalEntries} variant="outlined" size="small">
              Load Journal Entries
            </Button>
          </Box>

          {dashboardData && (
            <Grid container spacing={3} sx={{ mb: 3 }}>
              <Grid item xs={12} md={4}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" color="primary">
                      GHS {dashboardData.ifrs17.total_csm_balance.toLocaleString()}
                    </Typography>
                    <Typography variant="body2" color="textSecondary">
                      Total CSM Balance (Unearned Profit)
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
              <Grid item xs={12} md={4}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" color="warning.main">
                      GHS {dashboardData.ifrs17.total_risk_adjustment.toLocaleString()}
                    </Typography>
                    <Typography variant="body2" color="textSecondary">
                      Total Risk Adjustment
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
              <Grid item xs={12} md={4}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" color="success.main">
                      GHS {dashboardData.ifrs17.insurance_revenue_ytd.toLocaleString()}
                    </Typography>
                    <Typography variant="body2" color="textSecondary">
                      Insurance Revenue YTD
                    </Typography>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          )}

          {journalEntries.length > 0 && (
            <Card>
              <CardContent>
                <Typography variant="h6" gutterBottom>Recent Journal Entries</Typography>
                <TableContainer>
                  <Table size="small">
                    <TableHead>
                      <TableRow>
                        <TableCell>JE Number</TableCell>
                        <TableCell>Date</TableCell>
                        <TableCell>Type</TableCell>
                        <TableCell align="right">Debit</TableCell>
                        <TableCell align="right">Credit</TableCell>
                        <TableCell>Status</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {journalEntries.slice(0, 10).map((je) => (
                        <TableRow key={je.je_id}>
                          <TableCell>{je.je_number}</TableCell>
                          <TableCell>{je.je_date}</TableCell>
                          <TableCell>{je.je_type.replace('_', ' ')}</TableCell>
                          <TableCell align="right">{je.total_debit.toLocaleString()}</TableCell>
                          <TableCell align="right">{je.total_credit.toLocaleString()}</TableCell>
                          <TableCell>
                            <Chip 
                              label={je.status} 
                              color={je.status === 'posted' ? 'success' : 'warning'}
                              size="small"
                            />
                          </TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
              </CardContent>
            </Card>
          )}

          {trialBalance && (
            <Card sx={{ mt: 3 }}>
              <CardContent>
                <Typography variant="h6" gutterBottom>
                  Trial Balance as of {trialBalance.as_of_date}
                </Typography>
                <TableContainer sx={{ maxHeight: 400 }}>
                  <Table size="small">
                    <TableHead>
                      <TableRow>
                        <TableCell>Account Code</TableCell>
                        <TableCell>Account Name</TableCell>
                        <TableCell>Type</TableCell>
                        <TableCell align="right">Opening</TableCell>
                        <TableCell align="right">Debits</TableCell>
                        <TableCell align="right">Credits</TableCell>
                        <TableCell align="right">Closing</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {trialBalance.trial_balance.map((account: any) => (
                        <TableRow key={account.account_code}>
                          <TableCell>{account.account_code}</TableCell>
                          <TableCell>{account.account_name}</TableCell>
                          <TableCell>
                            <Chip label={account.account_type} size="small" />
                          </TableCell>
                          <TableCell align="right">{account.opening_balance.toLocaleString()}</TableCell>
                          <TableCell align="right">{account.period_debits.toLocaleString()}</TableCell>
                          <TableCell align="right">{account.period_credits.toLocaleString()}</TableCell>
                          <TableCell align="right">{account.closing_balance.toLocaleString()}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </TableContainer>
                <Divider sx={{ my: 2 }} />
                <Grid container spacing={2}>
                  <Grid item xs={6}>
                    <Typography variant="body2">
                      <strong>Total Debits: GHS {trialBalance.total_debits.toLocaleString()}</strong>
                    </Typography>
                  </Grid>
                  <Grid item xs={6}>
                    <Typography variant="body2">
                      <strong>Total Credits: GHS {trialBalance.total_credits.toLocaleString()}</strong>
                    </Typography>
                  </Grid>
                </Grid>
              </CardContent>
            </Card>
          )}
        </TabPanel>

        <TabPanel value={tabValue} index={2}>
          <Typography variant="h6" gutterBottom>Solvency & Risk Management</Typography>
          
          {dashboardData && (
            <Grid container spacing={3}>
              <Grid item xs={12} md={6}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>Capital Adequacy</Typography>
                    <Typography variant="h3" color={
                      dashboardData.solvency.solvency_ratio >= 150 ? 'success.main' : 'warning.main'
                    }>
                      {dashboardData.solvency.solvency_ratio.toFixed(1)}%
                    </Typography>
                    <Typography variant="body1" sx={{ mb: 2, textTransform: 'capitalize' }}>
                      Status: {dashboardData.solvency.status.replace('_', ' ')}
                    </Typography>
                    
                    <List>
                      <ListItem>
                        <ListItemText 
                          primary="Available Capital" 
                          secondary={`GHS ${dashboardData.solvency.available_capital.toLocaleString()}`}
                        />
                      </ListItem>
                      <ListItem>
                        <ListItemText 
                          primary="Required Capital" 
                          secondary={`GHS ${dashboardData.solvency.required_capital.toLocaleString()}`}
                        />
                      </ListItem>
                      <ListItem>
                        <ListItemText 
                          primary="Capital Surplus" 
                          secondary={`GHS ${(dashboardData.solvency.available_capital - dashboardData.solvency.required_capital).toLocaleString()}`}
                        />
                      </ListItem>
                    </List>
                  </CardContent>
                </Card>
              </Grid>

              <Grid item xs={12} md={6}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>Risk Indicators</Typography>
                    
                    <Box sx={{ mb: 2 }}>
                      <Typography variant="body2">Solvency Coverage Ratio</Typography>
                      <LinearProgress 
                        variant="determinate" 
                        value={Math.min(100, (dashboardData.solvency.solvency_ratio / 200) * 100)} 
                        sx={{ height: 10, borderRadius: 5 }}
                        color={dashboardData.solvency.solvency_ratio >= 150 ? 'success' : 'warning'}
                      />
                      <Typography variant="caption">
                        Target: 200% | Current: {dashboardData.solvency.solvency_ratio.toFixed(1)}%
                      </Typography>
                    </Box>

                    <Alert 
                      severity={dashboardData.solvency.solvency_ratio >= 150 ? 'success' : 'warning'}
                      sx={{ mb: 2 }}
                    >
                      {dashboardData.solvency.solvency_ratio >= 150 
                        ? 'Capital position is healthy and above regulatory requirements'
                        : 'Capital position requires monitoring - consider capital management actions'
                      }
                    </Alert>

                    <List>
                      <ListItem>
                        <ListItemIcon><Security /></ListItemIcon>
                        <ListItemText 
                          primary="Fraud Alerts Today" 
                          secondary={`${dashboardData.operational.fraud_alerts} alerts requiring review`}
                        />
                      </ListItem>
                      <ListItem>
                        <ListItemIcon><Speed /></ListItemIcon>
                        <ListItemText 
                          primary="System Performance" 
                          secondary={`${dashboardData.operational.system_uptime} uptime`}
                        />
                      </ListItem>
                    </List>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          )}
        </TabPanel>

        <TabPanel value={tabValue} index={3}>
          <Typography variant="h6" gutterBottom>System Diagnostics & Health</Typography>
          
          {systemStatus && (
            <Grid container spacing={3}>
              <Grid item xs={12} md={8}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>Component Status</Typography>
                    <List>
                      {Object.entries(systemStatus.components).map(([component, status]) => (
                        <ListItem key={component}>
                          <ListItemIcon>
                            {getStatusIcon(status)}
                          </ListItemIcon>
                          <ListItemText 
                            primary={component.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                            secondary={status}
                          />
                          <Chip 
                            label={status.includes('operational') ? 'Healthy' : 'Issue'}
                            color={getStatusColor(status)}
                            size="small"
                          />
                        </ListItem>
                      ))}
                    </List>
                  </CardContent>
                </Card>
              </Grid>

              <Grid item xs={12} md={4}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>System Info</Typography>
                    <List>
                      <ListItem>
                        <ListItemText 
                          primary="Platform" 
                          secondary={systemStatus.platform}
                        />
                      </ListItem>
                      <ListItem>
                        <ListItemText 
                          primary="Version" 
                          secondary={systemStatus.version}
                        />
                      </ListItem>
                      <ListItem>
                        <ListItemText 
                          primary="Last Updated" 
                          secondary={new Date(systemStatus.timestamp).toLocaleString()}
                        />
                      </ListItem>
                    </List>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          )}
        </TabPanel>
      </Paper>

      {/* Complete Business Cycle Dialog */}
      <Dialog open={businessCycleDialog} onClose={() => setBusinessCycleDialog(false)} maxWidth="md" fullWidth>
        <DialogTitle>🚀 Complete Business Cycle Demo</DialogTitle>
        <DialogContent>
          <Typography variant="body2" sx={{ mb: 2 }}>
            This will demonstrate the complete end-to-end insurance business process:
            Quote → Underwriting → Policy → IFRS17 → GL Posting → Solvency Update
          </Typography>
          <Grid container spacing={2}>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Customer Name"
                value={businessCycleForm.customer_name}
                onChange={(e) => setBusinessCycleForm({...businessCycleForm, customer_name: e.target.value})}
                sx={{ mb: 2 }}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                select
                label="Product"
                value={businessCycleForm.product_id}
                onChange={(e) => setBusinessCycleForm({...businessCycleForm, product_id: e.target.value})}
                sx={{ mb: 2 }}
              >
                <MenuItem value="MOTOR_COMP_001">Motor Comprehensive</MenuItem>
                <MenuItem value="MOTOR_TP_001">Motor Third Party</MenuItem>
                <MenuItem value="PROPERTY_001">Property Insurance</MenuItem>
              </TextField>
            </Grid>
            <Grid item xs={12} md={4}>
              <TextField
                fullWidth
                label="Sum Assured (GHS)"
                value={businessCycleForm.sum_assured}
                onChange={(e) => setBusinessCycleForm({...businessCycleForm, sum_assured: e.target.value})}
              />
            </Grid>
            <Grid item xs={12} md={4}>
              <TextField
                fullWidth
                label="Age"
                type="number"
                value={businessCycleForm.age}
                onChange={(e) => setBusinessCycleForm({...businessCycleForm, age: e.target.value})}
              />
            </Grid>
            <Grid item xs={12} md={4}>
              <TextField
                fullWidth
                select
                label="Location"
                value={businessCycleForm.location}
                onChange={(e) => setBusinessCycleForm({...businessCycleForm, location: e.target.value})}
              >
                <MenuItem value="accra">Accra</MenuItem>
                <MenuItem value="kumasi">Kumasi</MenuItem>
                <MenuItem value="tamale">Tamale</MenuItem>
              </TextField>
            </Grid>
          </Grid>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setBusinessCycleDialog(false)}>Cancel</Button>
          <Button onClick={processCompleteBusinessCycle} variant="contained" disabled={loading}>
            {loading ? 'Processing...' : 'Run Complete Cycle'}
          </Button>
        </DialogActions>
      </Dialog>

      {/* Quote Dialog */}
      <Dialog open={quoteDialog} onClose={() => setQuoteDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Generate Insurance Quote</DialogTitle>
        <DialogContent>
          <Grid container spacing={2} sx={{ mt: 1 }}>
            <Grid item xs={12}>
              <TextField
                fullWidth
                select
                label="Product"
                value={quoteForm.product_id}
                onChange={(e) => setQuoteForm({...quoteForm, product_id: e.target.value})}
              >
                <MenuItem value="MOTOR_COMP_001">Motor Comprehensive</MenuItem>
                <MenuItem value="MOTOR_TP_001">Motor Third Party</MenuItem>
                <MenuItem value="PROPERTY_001">Property Insurance</MenuItem>
              </TextField>
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Sum Assured (GHS)"
                value={quoteForm.sum_assured}
                onChange={(e) => setQuoteForm({...quoteForm, sum_assured: e.target.value})}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Age"
                type="number"
                value={quoteForm.age}
                onChange={(e) => setQuoteForm({...quoteForm, age: e.target.value})}
              />
            </Grid>
          </Grid>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setQuoteDialog(false)}>Cancel</Button>
          <Button onClick={generateQuote} variant="contained" disabled={loading}>
            Generate Quote
          </Button>
        </DialogActions>
      </Dialog>

      {/* Claim Dialog */}
      <Dialog open={claimDialog} onClose={() => setClaimDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Report Insurance Claim</DialogTitle>
        <DialogContent>
          <Grid container spacing={2} sx={{ mt: 1 }}>
            <Grid item xs={12}>
              <TextField
                fullWidth
                multiline
                rows={3}
                label="Loss Description"
                value={claimForm.description}
                onChange={(e) => setClaimForm({...claimForm, description: e.target.value})}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Estimated Loss Amount (GHS)"
                value={claimForm.estimated_amount}
                onChange={(e) => setClaimForm({...claimForm, estimated_amount: e.target.value})}
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Loss Location"
                value={claimForm.location}
                onChange={(e) => setClaimForm({...claimForm, location: e.target.value})}
              />
            </Grid>
          </Grid>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setClaimDialog(false)}>Cancel</Button>
          <Button onClick={reportClaim} variant="contained" disabled={loading}>
            Report Claim
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  )
}