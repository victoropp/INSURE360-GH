import React from 'react'
import { Card, CardContent, CardHeader } from '@mui/material'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

const data = [
  { status: 'Pending', count: 45 },
  { status: 'Processing', count: 28 },
  { status: 'Approved', count: 112 },
  { status: 'Rejected', count: 15 },
]

export const ClaimsChart: React.FC = () => {
  return (
    <Card>
      <CardHeader title="Claims by Status" />
      <CardContent>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="status" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="count" fill="#82ca9d" />
          </BarChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  )
}