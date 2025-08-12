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
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  IconButton,
  LinearProgress
} from '@mui/material'
import {
  FileDownload,
  Print,
  Email,
  Schedule,
  TrendingUp,
  TrendingDown
} from '@mui/icons-material'

export default function ReportsPage() {
  const [reportType, setReportType] = useState('monthly')
  const [reportPeriod, setReportPeriod] = useState('2024-03')
  const [reportData, setReportData] = useState<any>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    fetchReportData()
  }, [])

  const fetchReportData = async () => {
    setLoading(true)
    try {
      const response = await fetch('http://localhost:9000/api/v1/reports/summary')
      const data = await response.json()
      setReportData(data)
    } catch (error) {
      console.error('Error fetching report data:', error)
    }
    setLoading(false)
  }

  const formatCurrency = (value: number) => `GHS ${value.toLocaleString()}`
  const formatPercentage = (value: number) => `${value.toFixed(1)}%`

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Box sx={{ mb: 3, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Typography variant="h4" component="h1">
          Reports & Analytics
        </Typography>
        <Box sx={{ display: 'flex', gap: 2 }}>
          <FormControl size="small" sx={{ minWidth: 120 }}>
            <InputLabel>Report Type</InputLabel>
            <Select
              value={reportType}
              label="Report Type"
              onChange={(e) => setReportType(e.target.value)}
            >
              <MenuItem value="monthly">Monthly</MenuItem>
              <MenuItem value="quarterly">Quarterly</MenuItem>
              <MenuItem value="annual">Annual</MenuItem>
            </Select>
          </FormControl>
          <FormControl size="small" sx={{ minWidth: 120 }}>
            <InputLabel>Period</InputLabel>
            <Select
              value={reportPeriod}
              label="Period"
              onChange={(e) => setReportPeriod(e.target.value)}
            >
              <MenuItem value="2024-03">March 2024</MenuItem>
              <MenuItem value="2024-02">February 2024</MenuItem>
              <MenuItem value="2024-01">January 2024</MenuItem>
            </Select>
          </FormControl>
          <Button variant="contained" onClick={fetchReportData}>
            Generate Report
          </Button>
        </Box>
      </Box>

      {loading && <LinearProgress sx={{ mb: 2 }} />}

      {/* Financial Summary */}
      <Typography variant="h5" sx={{ mb: 2 }}>
        Financial Summary - March 2024
      </Typography>
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Gross Written Premium
              </Typography>
              <Typography variant="h5">
                {formatCurrency(reportData?.monthly_summary?.gross_written_premium || 0)}
              </Typography>
              <Box sx={{ display: 'flex', alignItems: 'center', mt: 1 }}>
                <TrendingUp color="success" sx={{ mr: 0.5 }} />
                <Typography variant="body2" color="success.main">
                  +12.5% vs last month
                </Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>
        
        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Claims Paid
              </Typography>
              <Typography variant="h5">
                {formatCurrency(reportData?.monthly_summary?.claims_paid || 0)}
              </Typography>
              <Box sx={{ display: 'flex', alignItems: 'center', mt: 1 }}>
                <TrendingDown color="error" sx={{ mr: 0.5 }} />
                <Typography variant="body2" color="error.main">
                  +8.3% vs last month
                </Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Operating Expenses
              </Typography>
              <Typography variant="h5">
                {formatCurrency(reportData?.monthly_summary?.operating_expenses || 0)}
              </Typography>
              <Box sx={{ display: 'flex', alignItems: 'center', mt: 1 }}>
                <TrendingDown color="success" sx={{ mr: 0.5 }} />
                <Typography variant="body2" color="success.main">
                  -3.2% vs last month
                </Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Net Profit
              </Typography>
              <Typography variant="h5" color="primary">
                {formatCurrency(reportData?.monthly_summary?.net_profit || 0)}
              </Typography>
              <Box sx={{ display: 'flex', alignItems: 'center', mt: 1 }}>
                <TrendingUp color="success" sx={{ mr: 0.5 }} />
                <Typography variant="body2" color="success.main">
                  +18.7% vs last month
                </Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Key Performance Indicators */}
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Key Performance Ratios
              </Typography>
              <TableContainer>
                <Table>
                  <TableBody>
                    <TableRow>
                      <TableCell>Loss Ratio</TableCell>
                      <TableCell align="right">
                        <Typography variant="h6">
                          {formatPercentage(reportData?.key_ratios?.loss_ratio || 0)}
                        </Typography>
                      </TableCell>
                      <TableCell>
                        <Typography variant="body2" color={reportData?.key_ratios?.loss_ratio > 70 ? 'error.main' : 'success.main'}>
                          {reportData?.key_ratios?.loss_ratio > 70 ? 'Above target' : 'Within target'}
                        </Typography>
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>Expense Ratio</TableCell>
                      <TableCell align="right">
                        <Typography variant="h6">
                          {formatPercentage(reportData?.key_ratios?.expense_ratio || 0)}
                        </Typography>
                      </TableCell>
                      <TableCell>
                        <Typography variant="body2" color="success.main">
                          Optimal
                        </Typography>
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>Combined Ratio</TableCell>
                      <TableCell align="right">
                        <Typography variant="h6">
                          {formatPercentage(reportData?.key_ratios?.combined_ratio || 0)}
                        </Typography>
                      </TableCell>
                      <TableCell>
                        <Typography variant="body2" color="success.main">
                          Profitable
                        </Typography>
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>Return on Equity</TableCell>
                      <TableCell align="right">
                        <Typography variant="h6">
                          {formatPercentage(reportData?.key_ratios?.return_on_equity || 0)}
                        </Typography>
                      </TableCell>
                      <TableCell>
                        <Typography variant="body2" color="success.main">
                          Above benchmark
                        </Typography>
                      </TableCell>
                    </TableRow>
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Year-to-Date Performance
              </Typography>
              <TableContainer>
                <Table>
                  <TableBody>
                    <TableRow>
                      <TableCell>Gross Written Premium</TableCell>
                      <TableCell align="right">
                        <Typography variant="h6">
                          {formatCurrency(reportData?.year_to_date?.gross_written_premium || 0)}
                        </Typography>
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>Claims Paid</TableCell>
                      <TableCell align="right">
                        <Typography variant="h6">
                          {formatCurrency(reportData?.year_to_date?.claims_paid || 0)}
                        </Typography>
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>Operating Expenses</TableCell>
                      <TableCell align="right">
                        <Typography variant="h6">
                          {formatCurrency(reportData?.year_to_date?.operating_expenses || 0)}
                        </Typography>
                      </TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell><strong>Net Profit</strong></TableCell>
                      <TableCell align="right">
                        <Typography variant="h6" color="primary">
                          <strong>{formatCurrency(reportData?.year_to_date?.net_profit || 0)}</strong>
                        </Typography>
                      </TableCell>
                    </TableRow>
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Available Reports */}
      <Typography variant="h5" sx={{ mt: 4, mb: 2 }}>
        Available Reports
      </Typography>
      <Grid container spacing={2}>
        {[
          { name: 'NIC Quarterly Return', type: 'Regulatory', lastGenerated: '2024-03-01' },
          { name: 'IFRS 17 Disclosure Report', type: 'Financial', lastGenerated: '2024-03-15' },
          { name: 'Solvency Assessment Report', type: 'Regulatory', lastGenerated: '2024-03-10' },
          { name: 'Claims Analysis Report', type: 'Operational', lastGenerated: '2024-03-18' },
          { name: 'Premium Collection Report', type: 'Operational', lastGenerated: '2024-03-20' },
          { name: 'Risk Assessment Report', type: 'Risk', lastGenerated: '2024-03-05' }
        ].map((report) => (
          <Grid item xs={12} md={6} key={report.name}>
            <Paper sx={{ p: 2 }}>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <Box>
                  <Typography variant="subtitle1">{report.name}</Typography>
                  <Typography variant="body2" color="textSecondary">
                    Type: {report.type} | Last Generated: {report.lastGenerated}
                  </Typography>
                </Box>
                <Box>
                  <IconButton size="small" color="primary">
                    <FileDownload />
                  </IconButton>
                  <IconButton size="small" color="primary">
                    <Print />
                  </IconButton>
                  <IconButton size="small" color="primary">
                    <Email />
                  </IconButton>
                  <IconButton size="small" color="primary">
                    <Schedule />
                  </IconButton>
                </Box>
              </Box>
            </Paper>
          </Grid>
        ))}
      </Grid>
    </Box>
  )
}