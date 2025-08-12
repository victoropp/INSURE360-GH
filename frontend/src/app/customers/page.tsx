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
  Avatar,
  Chip,
  TextField,
  InputAdornment
} from '@mui/material'
import {
  Add,
  Edit,
  Visibility,
  Email,
  Phone,
  Search
} from '@mui/icons-material'

interface Customer {
  id: string
  name: string
  email: string
  policies: number
  total_premium: number
}

export default function CustomersPage() {
  const [customers, setCustomers] = useState<Customer[]>([])
  const [searchTerm, setSearchTerm] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchCustomers()
  }, [])

  const fetchCustomers = async () => {
    setLoading(true)
    try {
      const response = await fetch('http://localhost:9000/api/v1/customers')
      const data = await response.json()
      setCustomers(data)
    } catch (error) {
      console.error('Error fetching customers:', error)
    }
    setLoading(false)
  }

  const filteredCustomers = customers.filter(customer =>
    customer.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    customer.email.toLowerCase().includes(searchTerm.toLowerCase())
  )

  const totalCustomers = customers.length
  const totalPolicies = customers.reduce((sum, c) => sum + c.policies, 0)
  const totalPremium = customers.reduce((sum, c) => sum + c.total_premium, 0)

  return (
    <Box sx={{ flexGrow: 1 }}>
      <Box sx={{ mb: 3, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Typography variant="h4" component="h1">
          Customer Management
        </Typography>
        <Button
          variant="contained"
          startIcon={<Add />}
        >
          Add Customer
        </Button>
      </Box>

      {/* Search Bar */}
      <Box sx={{ mb: 3 }}>
        <TextField
          fullWidth
          placeholder="Search customers by name or email..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          InputProps={{
            startAdornment: (
              <InputAdornment position="start">
                <Search />
              </InputAdornment>
            ),
          }}
        />
      </Box>

      {/* Summary Cards */}
      <Box sx={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: 3, mb: 3 }}>
        <Card>
          <CardContent>
            <Typography color="textSecondary" gutterBottom>
              Total Customers
            </Typography>
            <Typography variant="h4">
              {totalCustomers}
            </Typography>
            <Typography variant="body2" color="success.main">
              +12% this month
            </Typography>
          </CardContent>
        </Card>
        
        <Card>
          <CardContent>
            <Typography color="textSecondary" gutterBottom>
              Active Policies
            </Typography>
            <Typography variant="h4">
              {totalPolicies}
            </Typography>
            <Typography variant="body2" color="textSecondary">
              Avg {(totalPolicies / totalCustomers).toFixed(1)} per customer
            </Typography>
          </CardContent>
        </Card>

        <Card>
          <CardContent>
            <Typography color="textSecondary" gutterBottom>
              Total Premium Value
            </Typography>
            <Typography variant="h4">
              GHS {totalPremium.toLocaleString()}
            </Typography>
            <Typography variant="body2" color="textSecondary">
              Avg GHS {Math.round(totalPremium / totalCustomers).toLocaleString()} per customer
            </Typography>
          </CardContent>
        </Card>

        <Card>
          <CardContent>
            <Typography color="textSecondary" gutterBottom>
              Retention Rate
            </Typography>
            <Typography variant="h4">
              92%
            </Typography>
            <Typography variant="body2" color="success.main">
              Above industry average
            </Typography>
          </CardContent>
        </Card>
      </Box>

      {/* Customers Table */}
      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Customer</TableCell>
              <TableCell>Email</TableCell>
              <TableCell align="center">Policies</TableCell>
              <TableCell align="right">Total Premium</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {filteredCustomers.map((customer) => (
              <TableRow key={customer.id}>
                <TableCell>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                    <Avatar>{customer.name.charAt(0)}</Avatar>
                    <Typography>{customer.name}</Typography>
                  </Box>
                </TableCell>
                <TableCell>{customer.email}</TableCell>
                <TableCell align="center">
                  <Chip label={customer.policies} size="small" />
                </TableCell>
                <TableCell align="right">GHS {customer.total_premium.toLocaleString()}</TableCell>
                <TableCell>
                  <Chip 
                    label="Active" 
                    color="success"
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
                    <Email />
                  </IconButton>
                  <IconButton size="small" color="primary">
                    <Phone />
                  </IconButton>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </Box>
  )
}