'use client'

import { useState, useEffect } from 'react'
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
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
  TextField,
  MenuItem,
  Grid,
  Chip
} from '@mui/material'
import {
  Add,
  Edit,
  Visibility,
  Delete,
  FileDownload
} from '@mui/icons-material'

interface Policy {
  id: string
  policy_number: string
  product_type: string
  customer_name: string
  premium: number
  sum_insured: number
  start_date: string
  end_date: string
  status: string
}

export default function PoliciesPage() {
  const [policies, setPolicies] = useState<Policy[]>([])
  const [openDialog, setOpenDialog] = useState(false)
  const [newPolicy, setNewPolicy] = useState({
    policy_number: '',
    product_type: 'Motor Insurance',
    customer_name: '',
    premium: 0,
    sum_insured: 0,
    start_date: new Date().toISOString().split('T')[0],
    end_date: new Date(Date.now() + 365 * 24 * 60 * 60 * 1000).toISOString().split('T')[0]
  })

  useEffect(() => {
    fetchPolicies()
  }, [])

  const fetchPolicies = async () => {
    try {
      const response = await fetch('http://localhost:9000/api/v1/policies')
      const data = await response.json()
      setPolicies(data)
    } catch (error) {
      console.error('Error fetching policies:', error)
    }
  }

  const handleCreatePolicy = async () => {
    try {
      const response = await fetch('http://localhost:9000/api/v1/policies', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newPolicy)
      })
      
      if (response.ok) {
        setOpenDialog(false)
        fetchPolicies()
        // Reset form
        setNewPolicy({
          policy_number: '',
          product_type: 'Motor Insurance',
          customer_name: '',
          premium: 0,
          sum_insured: 0,
          start_date: new Date().toISOString().split('T')[0],
          end_date: new Date(Date.now() + 365 * 24 * 60 * 60 * 1000).toISOString().split('T')[0]
        })
      }
    } catch (error) {
      console.error('Error creating policy:', error)
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return 'success'
      case 'expired': return 'error'
      case 'cancelled': return 'warning'
      default: return 'default'
    }
  }

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Box sx={{ mb: 3, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Typography variant="h4" component="h1">
          Policy Management
        </Typography>
        <Button
          variant="contained"
          startIcon={<Add />}
          onClick={() => setOpenDialog(true)}
        >
          New Policy
        </Button>
      </Box>

      {/* Summary Cards */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Policies
              </Typography>
              <Typography variant="h4">
                {policies.length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Active Policies
              </Typography>
              <Typography variant="h4">
                {policies.filter(p => p.status === 'active').length}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Total Premium
              </Typography>
              <Typography variant="h4">
                GHS {policies.reduce((sum, p) => sum + p.premium, 0).toLocaleString()}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Avg Sum Insured
              </Typography>
              <Typography variant="h4">
                GHS {policies.length > 0 
                  ? Math.round(policies.reduce((sum, p) => sum + p.sum_insured, 0) / policies.length).toLocaleString()
                  : 0}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Policies Table */}
      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Policy Number</TableCell>
              <TableCell>Customer</TableCell>
              <TableCell>Product Type</TableCell>
              <TableCell align="right">Premium</TableCell>
              <TableCell align="right">Sum Insured</TableCell>
              <TableCell>Start Date</TableCell>
              <TableCell>End Date</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {policies.map((policy) => (
              <TableRow key={policy.id}>
                <TableCell>{policy.policy_number}</TableCell>
                <TableCell>{policy.customer_name}</TableCell>
                <TableCell>{policy.product_type}</TableCell>
                <TableCell align="right">GHS {policy.premium.toLocaleString()}</TableCell>
                <TableCell align="right">GHS {policy.sum_insured.toLocaleString()}</TableCell>
                <TableCell>{new Date(policy.start_date).toLocaleDateString()}</TableCell>
                <TableCell>{new Date(policy.end_date).toLocaleDateString()}</TableCell>
                <TableCell>
                  <Chip 
                    label={policy.status} 
                    color={getStatusColor(policy.status) as any}
                    size="small"
                  />
                </TableCell>
                <TableCell>
                  <IconButton size="small" color="primary">
                    <Visibility />
                  </IconButton>
                  <IconButton size="small" color="primary">
                    <Edit />
                  </IconButton>
                  <IconButton size="small" color="primary">
                    <FileDownload />
                  </IconButton>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

      {/* Create Policy Dialog */}
      <Dialog open={openDialog} onClose={() => setOpenDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Create New Policy</DialogTitle>
        <DialogContent>
          <Grid container spacing={2} sx={{ mt: 1 }}>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Policy Number"
                value={newPolicy.policy_number}
                onChange={(e) => setNewPolicy({ ...newPolicy, policy_number: e.target.value })}
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Customer Name"
                value={newPolicy.customer_name}
                onChange={(e) => setNewPolicy({ ...newPolicy, customer_name: e.target.value })}
              />
            </Grid>
            <Grid item xs={12}>
              <TextField
                fullWidth
                select
                label="Product Type"
                value={newPolicy.product_type}
                onChange={(e) => setNewPolicy({ ...newPolicy, product_type: e.target.value })}
              >
                <MenuItem value="Motor Insurance">Motor Insurance</MenuItem>
                <MenuItem value="Life Insurance">Life Insurance</MenuItem>
                <MenuItem value="Health Insurance">Health Insurance</MenuItem>
                <MenuItem value="Property Insurance">Property Insurance</MenuItem>
              </TextField>
            </Grid>
            <Grid item xs={6}>
              <TextField
                fullWidth
                label="Premium"
                type="number"
                value={newPolicy.premium}
                onChange={(e) => setNewPolicy({ ...newPolicy, premium: parseFloat(e.target.value) })}
              />
            </Grid>
            <Grid item xs={6}>
              <TextField
                fullWidth
                label="Sum Insured"
                type="number"
                value={newPolicy.sum_insured}
                onChange={(e) => setNewPolicy({ ...newPolicy, sum_insured: parseFloat(e.target.value) })}
              />
            </Grid>
            <Grid item xs={6}>
              <TextField
                fullWidth
                label="Start Date"
                type="date"
                value={newPolicy.start_date}
                onChange={(e) => setNewPolicy({ ...newPolicy, start_date: e.target.value })}
                InputLabelProps={{ shrink: true }}
              />
            </Grid>
            <Grid item xs={6}>
              <TextField
                fullWidth
                label="End Date"
                type="date"
                value={newPolicy.end_date}
                onChange={(e) => setNewPolicy({ ...newPolicy, end_date: e.target.value })}
                InputLabelProps={{ shrink: true }}
              />
            </Grid>
          </Grid>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenDialog(false)}>Cancel</Button>
          <Button onClick={handleCreatePolicy} variant="contained">Create Policy</Button>
        </DialogActions>
      </Dialog>
    </Box>
  )
}