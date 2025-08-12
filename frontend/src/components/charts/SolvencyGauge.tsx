import React from 'react'
import { Card, CardContent, CardHeader, Typography, Box } from '@mui/material'
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts'

const data = [
  { name: 'Capital Available', value: 185 },
  { name: 'Required', value: 100 },
]

const COLORS = ['#0088FE', '#00C49F']

export const SolvencyGauge: React.FC = () => {
  const solvencyRatio = 185 // 185% solvency ratio
  
  return (
    <Card>
      <CardHeader title="Solvency Ratio (NIC)" />
      <CardContent>
        <Box textAlign="center">
          <Typography variant="h2" color="primary">
            {solvencyRatio}%
          </Typography>
          <Typography variant="body2" color="textSecondary">
            Well above regulatory minimum of 150%
          </Typography>
        </Box>
        <ResponsiveContainer width="100%" height={200}>
          <PieChart>
            <Pie
              data={data}
              cx="50%"
              cy="50%"
              innerRadius={60}
              outerRadius={80}
              fill="#8884d8"
              paddingAngle={5}
              dataKey="value"
            >
              {data.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  )
}