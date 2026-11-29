import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'

import AppLayout from './layouts/AppLayout'
import Dashboard from './features/dashboard/Dashboard'
import Deliveries from './features/deliveries/Deliveries'
import Employees from './features/employees/Employees'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<AppLayout />}>
          <Route index element={<Dashboard />} />
          <Route path="deliveries" element={<Deliveries />} />
          <Route path="employees" element={<Employees />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App
