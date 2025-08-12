'use client'

import { useState, useEffect } from 'react'
import {
  Box,
  Card,
  CardContent,
  Typography,
  Tabs,
  Tab,
  TextField,
  Button,
  Switch,
  FormControlLabel,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Divider,
  Alert,
  Grid,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Chip,
  LinearProgress,
  Autocomplete,
  InputAdornment
} from '@mui/material'
import {
  Save,
  Security,
  Notifications,
  Business,
  AccountBalance,
  CurrencyExchange,
  TrendingUp,
  Add,
  Delete,
  Edit,
  Refresh,
  Download,
  Upload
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

export default function SettingsPage() {
  const [tabValue, setTabValue] = useState(0)
  const [saved, setSaved] = useState(false)
  const [loading, setLoading] = useState(false)
  
  // Company settings
  const [companySettings, setCompanySettings] = useState({
    name: 'INSURE360 Ghana Ltd',
    regNumber: 'CS123456789',
    taxId: 'GHA-TAX-9876',
    address: '123 Independence Avenue, Accra, Ghana',
    phone: '+233 20 123 4567',
    email: 'info@insure360.gh'
  })

  // Compliance settings
  const [complianceSettings, setComplianceSettings] = useState({
    nicLicenseNumber: 'NIC/2024/001',
    solvencyThreshold: 150,
    reportingFrequency: 'quarterly',
    ifrs17Enabled: true,
    autoCalculate: true
  })

  // Notification settings
  const [notifications, setNotifications] = useState({
    emailAlerts: true,
    smsAlerts: false,
    claimAlerts: true,
    policyRenewalAlerts: true,
    complianceAlerts: true,
    systemAlerts: true
  })

  // Exchange Rate settings
  const [exchangeRates, setExchangeRates] = useState<any[]>([])
  const [currencies, setCurrencies] = useState<any[]>([])
  const [currencySettings, setCurrencySettings] = useState({
    baseCurrency: 'GHS',
    reportingCurrency: 'GHS',
    autoUpdate: true,
    updateFrequency: 'daily',
    triangulationEnabled: true,
    rateTolerance: 0.05
  })
  const [openRateDialog, setOpenRateDialog] = useState(false)
  const [selectedRate, setSelectedRate] = useState<any>(null)
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0])
  const [rateCalendar, setRateCalendar] = useState<any>(null)
  const [viewMode, setViewMode] = useState<'table' | 'calendar'>('table')
  const [newRate, setNewRate] = useState({
    from_currency: 'USD',
    to_currency: 'GHS',
    rate: 0,
    rate_type: 'spot',
    source: 'Manual Entry',
    date: new Date().toISOString().split('T')[0]
  })

  // Load exchange rates on mount
  useEffect(() => {
    loadExchangeRates()
    loadCurrencies()
  }, [])

  const loadExchangeRates = async (date?: string) => {
    setLoading(true)
    try {
      const targetDate = date || selectedDate
      // Load rates for specific date
      const dateResponse = await fetch(`http://localhost:9000/api/v1/exchange-rates/rates/date/${targetDate}`)
      if (dateResponse.ok) {
        const dateData = await dateResponse.json()
        const ratesArray = Object.values(dateData.rates || {})
        setExchangeRates(ratesArray as any[])
      } else {
        // Fallback to current rates
        const response = await fetch('http://localhost:9000/api/v1/exchange-rates/current')
        const data = await response.json()
        setExchangeRates(data.rates || [])
      }
    } catch (error) {
      console.error('Error loading exchange rates:', error)
    } finally {
      setLoading(false)
    }
  }

  const loadRateCalendar = async () => {
    try {
      const date = new Date(selectedDate)
      const response = await fetch(
        `http://localhost:9000/api/v1/exchange-rates/rates/calendar?year=${date.getFullYear()}&month=${date.getMonth() + 1}`
      )
      const data = await response.json()
      setRateCalendar(data)
    } catch (error) {
      console.error('Error loading rate calendar:', error)
    }
  }

  const loadCurrencies = async () => {
    try {
      const response = await fetch('http://localhost:9000/api/v1/exchange-rates/currencies')
      const data = await response.json()
      setCurrencies(data.currencies || [])
      if (data.base_currency) {
        setCurrencySettings(prev => ({
          ...prev,
          baseCurrency: data.base_currency,
          reportingCurrency: data.reporting_currency || data.base_currency
        }))
      }
    } catch (error) {
      console.error('Error loading currencies:', error)
    }
  }

  const handleSaveRate = async () => {
    try {
      const rateDate = newRate.date || selectedDate
      const response = await fetch(`http://localhost:9000/api/v1/exchange-rates/rates/date/${rateDate}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify([{
          from_currency: newRate.from_currency,
          to_currency: newRate.to_currency,
          rate: newRate.rate,
          rate_type: newRate.rate_type,
          source: newRate.source,
          bid_rate: newRate.rate * 0.998,
          ask_rate: newRate.rate * 1.002
        }])
      })
      
      if (response.ok) {
        await loadExchangeRates(rateDate)
        if (viewMode === 'calendar') {
          await loadRateCalendar()
        }
        setOpenRateDialog(false)
        setSaved(true)
        setTimeout(() => setSaved(false), 3000)
        
        // Reset form
        setNewRate({
          from_currency: 'USD',
          to_currency: 'GHS',
          rate: 0,
          rate_type: 'spot',
          source: 'Manual Entry',
          date: selectedDate
        })
      }
    } catch (error) {
      console.error('Error saving rate:', error)
    }
  }

  const handleUpdateSettings = async () => {
    try {
      const response = await fetch('http://localhost:9000/api/v1/exchange-rates/settings', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          base_currency: currencySettings.baseCurrency,
          reporting_currency: currencySettings.reportingCurrency,
          auto_update_enabled: currencySettings.autoUpdate,
          update_frequency: currencySettings.updateFrequency,
          triangulation_enabled: currencySettings.triangulationEnabled,
          rate_tolerance: currencySettings.rateTolerance
        })
      })
      
      if (response.ok) {
        setSaved(true)
        setTimeout(() => setSaved(false), 3000)
      }
    } catch (error) {
      console.error('Error updating currency settings:', error)
    }
  }

  const handleSave = () => {
    setSaved(true)
    setTimeout(() => setSaved(false), 3000)
  }

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Typography variant="h4" component="h1" sx={{ mb: 3 }}>
        System Settings
      </Typography>

      {saved && (
        <Alert severity="success" sx={{ mb: 2 }}>
          Settings saved successfully!
        </Alert>
      )}

      <Card>
        <Tabs value={tabValue} onChange={(e, v) => setTabValue(v)} sx={{ borderBottom: 1, borderColor: 'divider' }}>
          <Tab icon={<Business />} label="Company" />
          <Tab icon={<AccountBalance />} label="Compliance" />
          <Tab icon={<CurrencyExchange />} label="Exchange Rates" />
          <Tab icon={<Notifications />} label="Notifications" />
          <Tab icon={<Security />} label="Security" />
        </Tabs>

        <TabPanel value={tabValue} index={0}>
          <Typography variant="h6" gutterBottom>
            Company Information
          </Typography>
          <Grid container spacing={3}>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Company Name"
                value={companySettings.name}
                onChange={(e) => setCompanySettings({ ...companySettings, name: e.target.value })}
                margin="normal"
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Registration Number"
                value={companySettings.regNumber}
                onChange={(e) => setCompanySettings({ ...companySettings, regNumber: e.target.value })}
                margin="normal"
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Tax ID"
                value={companySettings.taxId}
                onChange={(e) => setCompanySettings({ ...companySettings, taxId: e.target.value })}
                margin="normal"
              />
            </Grid>
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                label="Phone"
                value={companySettings.phone}
                onChange={(e) => setCompanySettings({ ...companySettings, phone: e.target.value })}
                margin="normal"
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Address"
                value={companySettings.address}
                onChange={(e) => setCompanySettings({ ...companySettings, address: e.target.value })}
                margin="normal"
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Email"
                value={companySettings.email}
                onChange={(e) => setCompanySettings({ ...companySettings, email: e.target.value })}
                margin="normal"
              />
            </Grid>
          </Grid>
          <Box sx={{ mt: 3 }}>
            <Button variant="contained" startIcon={<Save />} onClick={handleSave}>
              Save Company Settings
            </Button>
          </Box>
        </TabPanel>

        <TabPanel value={tabValue} index={1}>
          <Typography variant="h6" gutterBottom>
            Regulatory Compliance Settings
          </Typography>
          
          <Box sx={{ mb: 3 }}>
            <Typography variant="subtitle1" gutterBottom>
              NIC Compliance
            </Typography>
            <Grid container spacing={3}>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="NIC License Number"
                  value={complianceSettings.nicLicenseNumber}
                  onChange={(e) => setComplianceSettings({ ...complianceSettings, nicLicenseNumber: e.target.value })}
                  margin="normal"
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="Solvency Threshold (%)"
                  type="number"
                  value={complianceSettings.solvencyThreshold}
                  onChange={(e) => setComplianceSettings({ ...complianceSettings, solvencyThreshold: parseInt(e.target.value) })}
                  margin="normal"
                  helperText="Minimum solvency ratio required by NIC"
                />
              </Grid>
              <Grid item xs={12} md={6}>
                <FormControl fullWidth margin="normal">
                  <InputLabel>Reporting Frequency</InputLabel>
                  <Select
                    value={complianceSettings.reportingFrequency}
                    label="Reporting Frequency"
                    onChange={(e) => setComplianceSettings({ ...complianceSettings, reportingFrequency: e.target.value })}
                  >
                    <MenuItem value="monthly">Monthly</MenuItem>
                    <MenuItem value="quarterly">Quarterly</MenuItem>
                    <MenuItem value="annually">Annually</MenuItem>
                  </Select>
                </FormControl>
              </Grid>
            </Grid>
          </Box>

          <Divider sx={{ my: 3 }} />

          <Box>
            <Typography variant="subtitle1" gutterBottom>
              IFRS 17 Settings
            </Typography>
            <FormControlLabel
              control={
                <Switch
                  checked={complianceSettings.ifrs17Enabled}
                  onChange={(e) => setComplianceSettings({ ...complianceSettings, ifrs17Enabled: e.target.checked })}
                />
              }
              label="Enable IFRS 17 Compliance"
            />
            <FormControlLabel
              control={
                <Switch
                  checked={complianceSettings.autoCalculate}
                  onChange={(e) => setComplianceSettings({ ...complianceSettings, autoCalculate: e.target.checked })}
                />
              }
              label="Automatic CSM Calculations"
            />
          </Box>

          <Box sx={{ mt: 3 }}>
            <Button variant="contained" startIcon={<Save />} onClick={handleSave}>
              Save Compliance Settings
            </Button>
          </Box>
        </TabPanel>

        <TabPanel value={tabValue} index={2}>
          <Typography variant="h6" gutterBottom>
            Multi-Currency Exchange Rate Management
          </Typography>
          
          {loading && <LinearProgress sx={{ mb: 2 }} />}
          
          <Box sx={{ mb: 3 }}>
            <Typography variant="subtitle1" gutterBottom>
              Currency Configuration
            </Typography>
            <Grid container spacing={3}>
              <Grid item xs={12} md={6}>
                <FormControl fullWidth margin="normal">
                  <InputLabel>Base Currency</InputLabel>
                  <Select
                    value={currencySettings.baseCurrency}
                    label="Base Currency"
                    onChange={(e) => setCurrencySettings({ ...currencySettings, baseCurrency: e.target.value })}
                  >
                    {currencies.map((curr) => (
                      <MenuItem key={curr.code} value={curr.code}>
                        {curr.code} - {curr.name}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} md={6}>
                <FormControl fullWidth margin="normal">
                  <InputLabel>Reporting Currency</InputLabel>
                  <Select
                    value={currencySettings.reportingCurrency}
                    label="Reporting Currency"
                    onChange={(e) => setCurrencySettings({ ...currencySettings, reportingCurrency: e.target.value })}
                  >
                    {currencies.map((curr) => (
                      <MenuItem key={curr.code} value={curr.code}>
                        {curr.code} - {curr.name}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} md={6}>
                <FormControl fullWidth margin="normal">
                  <InputLabel>Update Frequency</InputLabel>
                  <Select
                    value={currencySettings.updateFrequency}
                    label="Update Frequency"
                    onChange={(e) => setCurrencySettings({ ...currencySettings, updateFrequency: e.target.value })}
                  >
                    <MenuItem value="realtime">Real-time</MenuItem>
                    <MenuItem value="hourly">Hourly</MenuItem>
                    <MenuItem value="daily">Daily</MenuItem>
                    <MenuItem value="weekly">Weekly</MenuItem>
                    <MenuItem value="monthly">Monthly</MenuItem>
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={12} md={6}>
                <TextField
                  fullWidth
                  label="Rate Tolerance (%)"
                  type="number"
                  value={currencySettings.rateTolerance * 100}
                  onChange={(e) => setCurrencySettings({ ...currencySettings, rateTolerance: parseFloat(e.target.value) / 100 })}
                  margin="normal"
                  InputProps={{
                    endAdornment: <InputAdornment position="end">%</InputAdornment>
                  }}
                  helperText="Maximum acceptable rate variance"
                />
              </Grid>
              <Grid item xs={12}>
                <FormControlLabel
                  control={
                    <Switch
                      checked={currencySettings.autoUpdate}
                      onChange={(e) => setCurrencySettings({ ...currencySettings, autoUpdate: e.target.checked })}
                    />
                  }
                  label="Enable Automatic Rate Updates"
                />
                <FormControlLabel
                  control={
                    <Switch
                      checked={currencySettings.triangulationEnabled}
                      onChange={(e) => setCurrencySettings({ ...currencySettings, triangulationEnabled: e.target.checked })}
                    />
                  }
                  label="Enable Cross-Currency Triangulation"
                />
              </Grid>
            </Grid>
            <Box sx={{ mt: 2 }}>
              <Button variant="contained" startIcon={<Save />} onClick={handleUpdateSettings}>
                Save Currency Settings
              </Button>
            </Box>
          </Box>

          <Divider sx={{ my: 3 }} />

          <Box>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                <Typography variant="subtitle1">
                  Exchange Rates for
                </Typography>
                <TextField
                  type="date"
                  size="small"
                  value={selectedDate}
                  onChange={(e) => {
                    setSelectedDate(e.target.value)
                    loadExchangeRates(e.target.value)
                  }}
                  InputLabelProps={{ shrink: true }}
                />
                <FormControl size="small">
                  <Select
                    value={viewMode}
                    onChange={(e) => {
                      setViewMode(e.target.value as 'table' | 'calendar')
                      if (e.target.value === 'calendar') {
                        loadRateCalendar()
                      }
                    }}
                  >
                    <MenuItem value="table">Table View</MenuItem>
                    <MenuItem value="calendar">Calendar View</MenuItem>
                  </Select>
                </FormControl>
              </Box>
              <Box>
                <Button startIcon={<Upload />} sx={{ mr: 1 }}>
                  Import
                </Button>
                <Button startIcon={<Download />} sx={{ mr: 1 }}>
                  Export
                </Button>
                <Button startIcon={<Refresh />} onClick={() => loadExchangeRates(selectedDate)} sx={{ mr: 1 }}>
                  Refresh
                </Button>
                <Button startIcon={<Add />} variant="contained" onClick={() => {
                  setNewRate(prev => ({ ...prev, date: selectedDate }))
                  setOpenRateDialog(true)
                }}>
                  Add Rate
                </Button>
              </Box>
            </Box>
            
            <TableContainer component={Paper}>
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell>From</TableCell>
                    <TableCell>To</TableCell>
                    <TableCell align="right">Rate</TableCell>
                    <TableCell align="right">Bid</TableCell>
                    <TableCell align="right">Ask</TableCell>
                    <TableCell>Type</TableCell>
                    <TableCell>Source</TableCell>
                    <TableCell>Status</TableCell>
                    <TableCell>Actions</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {exchangeRates.map((rate) => (
                    <TableRow key={rate.rate_id}>
                      <TableCell>
                        <Chip label={rate.from_currency} size="small" color="primary" />
                      </TableCell>
                      <TableCell>
                        <Chip label={rate.to_currency} size="small" />
                      </TableCell>
                      <TableCell align="right">
                        <Typography variant="body2" fontWeight="bold">
                          {rate.rate?.toFixed(4)}
                        </Typography>
                      </TableCell>
                      <TableCell align="right">{rate.bid_rate?.toFixed(4)}</TableCell>
                      <TableCell align="right">{rate.ask_rate?.toFixed(4)}</TableCell>
                      <TableCell>
                        <Chip label={rate.rate_type} size="small" variant="outlined" />
                      </TableCell>
                      <TableCell>{rate.source}</TableCell>
                      <TableCell>
                        <Chip 
                          label={rate.is_active ? 'Active' : 'Inactive'} 
                          size="small" 
                          color={rate.is_active ? 'success' : 'default'}
                        />
                      </TableCell>
                      <TableCell>
                        <IconButton size="small" onClick={() => {
                          setSelectedRate(rate)
                          setNewRate(rate)
                          setOpenRateDialog(true)
                        }}>
                          <Edit />
                        </IconButton>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          </Box>

          {/* Add/Edit Rate Dialog */}
          <Dialog open={openRateDialog} onClose={() => setOpenRateDialog(false)} maxWidth="sm" fullWidth>
            <DialogTitle>{selectedRate ? 'Edit Exchange Rate' : 'Add Exchange Rate'}</DialogTitle>
            <DialogContent>
              <Grid container spacing={2} sx={{ mt: 1 }}>
                <Grid item xs={12}>
                  <TextField
                    fullWidth
                    label="Rate Date"
                    type="date"
                    value={newRate.date}
                    onChange={(e) => setNewRate({ ...newRate, date: e.target.value })}
                    InputLabelProps={{ shrink: true }}
                    helperText="Select the date for this exchange rate"
                  />
                </Grid>
                <Grid item xs={6}>
                  <FormControl fullWidth>
                    <InputLabel>From Currency</InputLabel>
                    <Select
                      value={newRate.from_currency}
                      label="From Currency"
                      onChange={(e) => setNewRate({ ...newRate, from_currency: e.target.value })}
                    >
                      {currencies.map((curr) => (
                        <MenuItem key={curr.code} value={curr.code}>{curr.code}</MenuItem>
                      ))}
                    </Select>
                  </FormControl>
                </Grid>
                <Grid item xs={6}>
                  <FormControl fullWidth>
                    <InputLabel>To Currency</InputLabel>
                    <Select
                      value={newRate.to_currency}
                      label="To Currency"
                      onChange={(e) => setNewRate({ ...newRate, to_currency: e.target.value })}
                    >
                      {currencies.map((curr) => (
                        <MenuItem key={curr.code} value={curr.code}>{curr.code}</MenuItem>
                      ))}
                    </Select>
                  </FormControl>
                </Grid>
                <Grid item xs={12}>
                  <TextField
                    fullWidth
                    label="Exchange Rate"
                    type="number"
                    value={newRate.rate}
                    onChange={(e) => setNewRate({ ...newRate, rate: parseFloat(e.target.value) })}
                    InputProps={{
                      inputProps: { step: 0.0001, min: 0 }
                    }}
                  />
                </Grid>
                <Grid item xs={6}>
                  <FormControl fullWidth>
                    <InputLabel>Rate Type</InputLabel>
                    <Select
                      value={newRate.rate_type}
                      label="Rate Type"
                      onChange={(e) => setNewRate({ ...newRate, rate_type: e.target.value })}
                    >
                      <MenuItem value="spot">Spot</MenuItem>
                      <MenuItem value="forward">Forward</MenuItem>
                      <MenuItem value="fixing">Fixing</MenuItem>
                      <MenuItem value="average">Average</MenuItem>
                    </Select>
                  </FormControl>
                </Grid>
                <Grid item xs={6}>
                  <TextField
                    fullWidth
                    label="Source"
                    value={newRate.source}
                    onChange={(e) => setNewRate({ ...newRate, source: e.target.value })}
                  />
                </Grid>
              </Grid>
            </DialogContent>
            <DialogActions>
              <Button onClick={() => setOpenRateDialog(false)}>Cancel</Button>
              <Button onClick={handleSaveRate} variant="contained">Save</Button>
            </DialogActions>
          </Dialog>
        </TabPanel>

        <TabPanel value={tabValue} index={3}>
          <Typography variant="h6" gutterBottom>
            Notification Preferences
          </Typography>
          
          <Box sx={{ mb: 2 }}>
            <Typography variant="subtitle2" gutterBottom>
              Communication Channels
            </Typography>
            <FormControlLabel
              control={
                <Switch
                  checked={notifications.emailAlerts}
                  onChange={(e) => setNotifications({ ...notifications, emailAlerts: e.target.checked })}
                />
              }
              label="Email Notifications"
            />
            <FormControlLabel
              control={
                <Switch
                  checked={notifications.smsAlerts}
                  onChange={(e) => setNotifications({ ...notifications, smsAlerts: e.target.checked })}
                />
              }
              label="SMS Notifications"
            />
          </Box>

          <Divider sx={{ my: 2 }} />

          <Box>
            <Typography variant="subtitle2" gutterBottom>
              Alert Types
            </Typography>
            <FormControlLabel
              control={
                <Switch
                  checked={notifications.claimAlerts}
                  onChange={(e) => setNotifications({ ...notifications, claimAlerts: e.target.checked })}
                />
              }
              label="New Claim Alerts"
            />
            <FormControlLabel
              control={
                <Switch
                  checked={notifications.policyRenewalAlerts}
                  onChange={(e) => setNotifications({ ...notifications, policyRenewalAlerts: e.target.checked })}
                />
              }
              label="Policy Renewal Reminders"
            />
            <FormControlLabel
              control={
                <Switch
                  checked={notifications.complianceAlerts}
                  onChange={(e) => setNotifications({ ...notifications, complianceAlerts: e.target.checked })}
                />
              }
              label="Compliance Deadline Alerts"
            />
            <FormControlLabel
              control={
                <Switch
                  checked={notifications.systemAlerts}
                  onChange={(e) => setNotifications({ ...notifications, systemAlerts: e.target.checked })}
                />
              }
              label="System Status Alerts"
            />
          </Box>

          <Box sx={{ mt: 3 }}>
            <Button variant="contained" startIcon={<Save />} onClick={handleSave}>
              Save Notification Settings
            </Button>
          </Box>
        </TabPanel>

        <TabPanel value={tabValue} index={4}>
          <Typography variant="h6" gutterBottom>
            Security Settings
          </Typography>
          
          <Alert severity="info" sx={{ mb: 3 }}>
            For security reasons, some settings can only be changed by system administrators.
          </Alert>

          <Box sx={{ mb: 3 }}>
            <Typography variant="subtitle2" gutterBottom>
              Password Policy
            </Typography>
            <Typography variant="body2" color="textSecondary">
              • Minimum 8 characters
              • Must contain uppercase and lowercase letters
              • Must contain at least one number
              • Must contain at least one special character
              • Password expires every 90 days
            </Typography>
          </Box>

          <Box sx={{ mb: 3 }}>
            <Typography variant="subtitle2" gutterBottom>
              Two-Factor Authentication
            </Typography>
            <FormControlLabel
              control={<Switch defaultChecked />}
              label="Require 2FA for all users"
            />
          </Box>

          <Box sx={{ mb: 3 }}>
            <Typography variant="subtitle2" gutterBottom>
              Session Management
            </Typography>
            <TextField
              fullWidth
              label="Session Timeout (minutes)"
              type="number"
              defaultValue={30}
              margin="normal"
              helperText="Automatically log out users after this period of inactivity"
            />
          </Box>

          <Box sx={{ mb: 3 }}>
            <Typography variant="subtitle2" gutterBottom>
              API Access
            </Typography>
            <FormControlLabel
              control={<Switch defaultChecked />}
              label="Enable API access"
            />
            <FormControlLabel
              control={<Switch defaultChecked />}
              label="Require API key authentication"
            />
          </Box>

          <Box sx={{ mt: 3 }}>
            <Button variant="contained" startIcon={<Save />} onClick={handleSave}>
              Save Security Settings
            </Button>
          </Box>
        </TabPanel>
      </Card>
    </Box>
  )
}