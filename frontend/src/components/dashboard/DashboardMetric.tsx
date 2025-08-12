import React from 'react'
import { Card, CardContent, Typography, Box } from '@mui/material'
import { SvgIconComponent } from '@mui/icons-material'

interface DashboardMetricProps {
  title: string
  value: string | number
  change?: number
  icon: SvgIconComponent
  color?: string
}

export const DashboardMetric: React.FC<DashboardMetricProps> = ({
  title,
  value,
  change,
  icon: Icon,
  color = 'primary.main'
}) => {
  return (
    <Card sx={{ height: '100%' }}>
      <CardContent>
        <Box display="flex" justifyContent="space-between" alignItems="flex-start">
          <Box>
            <Typography color="textSecondary" gutterBottom variant="body2">
              {title}
            </Typography>
            <Typography variant="h4" component="div">
              {value}
            </Typography>
            {change !== undefined && (
              <Typography
                variant="body2"
                color={change > 0 ? 'success.main' : 'error.main'}
                sx={{ mt: 1 }}
              >
                {change > 0 ? '+' : ''}{change}%
              </Typography>
            )}
          </Box>
          <Icon sx={{ color, fontSize: 40 }} />
        </Box>
      </CardContent>
    </Card>
  )
}