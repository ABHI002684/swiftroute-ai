
import { useCallback, useEffect, useState } from 'react'
import { Plus, RefreshCw } from 'lucide-react'

import {
  cancelDelivery,
  createDelivery,
  getDeliveries,
  getEmployees,
  updateDelivery,
} from './services/deliveryService'

import type {
  Delivery,
  DeliveryCreate,
  DeliveryFilters as Filters,
  DeliveryUpdate,
  Employee,
} from './types/delivery'

import DeliveryFilters from './components/DeliveryFilters'
import DeliveryTable from './components/DeliveryTable'
import CreateDeliveryModal from './components/CreateDeliveryModal'
import UpdateDeliveryModal from './components/UpdateDeliveryModal'

function Deliveries() {
  const [deliveries, setDeliveries] = useState<Delivery[]>([])
  const [employees, setEmployees] = useState<Employee[]>([])
  const [filters, setFilters] = useState<Filters>({
    skip: 0,
    limit: 50,
  })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [creating, setCreating] = useState(false)
  const [selected, setSelected] = useState<Delivery | null>(null)
  const [readOnly, setReadOnly] = useState(false)

  const fetchData = useCallback(async () => {
    setLoading(true)
    setError('')

    try {
      const [deliveryData, employeeData] = await Promise.all([
        getDeliveries(filters),
        getEmployees(),
      ])

      setDeliveries(deliveryData)
      setEmployees(employeeData)
    } catch {
      setError('Unable to load deliveries. Check that the backend is running.')
    } finally {
      setLoading(false)
    }
  }, [filters])

  useEffect(() => {
  const controller = new AbortController()

  Promise.all([getDeliveries(filters), getEmployees()])
    .then(([deliveryData, employeeData]) => {
      if (controller.signal.aborted) return

      setDeliveries(deliveryData)
      setEmployees(employeeData)
      setError('')
    })
    .catch(() => {
      if (!controller.signal.aborted) {
        setError('Unable to load deliveries. Check that the backend is running.')
      }
    })
    .finally(() => {
      if (!controller.signal.aborted) {
        setLoading(false)
      }
    })

  return () => controller.abort()
}, [filters])

  const handleCreate = async (data: DeliveryCreate) => {
    await createDelivery(data)
    setFilters((current) => ({ ...current, skip: 0 }))
    await fetchData()
  }

  const handleUpdate = async (data: DeliveryUpdate) => {
    if (!selected) return
    await updateDelivery(selected.id, data)
    setSelected(null)
    await fetchData()
  }

  const handleCancel = async (delivery: Delivery) => {
    const confirmed = window.confirm(
      `Cancel delivery ${delivery.tracking_number}?`,
    )

    if (!confirmed) return

    try {
      await cancelDelivery(delivery.id)
      await fetchData()
    } catch {
      setError('Unable to cancel delivery.')
    }
  }

  const openView = (delivery: Delivery) => {
    setSelected(delivery)
    setReadOnly(true)
  }

  const openEdit = (delivery: Delivery) => {
    setSelected(delivery)
    setReadOnly(false)
  }

  return (
    <section className="dashboard-content">
      <div className="page-heading">
        <div>
          <div className="eyebrow">LOGISTICS MANAGEMENT</div>
          <h1>Deliveries</h1>
          <p>Monitor, manage and track your shipments.</p>
        </div>

        <div className="delivery-heading-actions">
          <button
            className="refresh-button"
            onClick={() => void fetchData()}
            disabled={loading}
          >
            <RefreshCw size={16} />
            Refresh
          </button>

          <button
            className="delivery-create-button"
            onClick={() => setCreating(true)}
          >
            <Plus size={17} />
            New delivery
          </button>
        </div>
      </div>

      {error && <div className="error-banner">{error}</div>}

      <div className="panel delivery-list-panel">
        <div className="delivery-list-heading">
          <div>
            <h2>All deliveries</h2>
            <p>{deliveries.length} records on this page</p>
          </div>
        </div>

        <DeliveryFilters
          filters={filters}
          onChange={setFilters}
        />

        {loading ? (
          <div className="loading-panel">
            <RefreshCw className="spin" size={22} />
            Loading deliveries...
          </div>
        ) : (
          <>
            <DeliveryTable
              deliveries={deliveries}
              onView={openView}
              onEdit={openEdit}
              onCancel={handleCancel}
            />

            <div className="delivery-pagination">
              <button
                disabled={filters.skip === 0}
                onClick={() =>
                  setFilters((current) => ({
                    ...current,
                    skip: Math.max(0, (current.skip ?? 0) - 50),
                  }))
                }
              >
                Previous
              </button>

              <span>
                Showing {deliveries.length} records
              </span>

              <button
                disabled={deliveries.length < (filters.limit ?? 50)}
                onClick={() =>
                  setFilters((current) => ({
                    ...current,
                    skip: (current.skip ?? 0) + 50,
                  }))
                }
              >
                Next
              </button>
            </div>
          </>
        )}
      </div>

      {creating && (
        <CreateDeliveryModal
          employees={employees}
          onClose={() => setCreating(false)}
          onSubmit={handleCreate}
        />
      )}

      {selected && (
  <UpdateDeliveryModal
    key={selected.id}
    delivery={selected}
    employees={employees}
    readOnly={readOnly}
    onClose={() => setSelected(null)}
    onSubmit={handleUpdate}
  />
)}
    </section>
  )
}

export default Deliveries
