import { useState, useMemo, useEffect } from 'react'
import { Wrench, Info } from 'lucide-react'
import RepairStats from '../components/repairs/RepairStats'
import RepairFilters from '../components/repairs/RepairFilters'
import RepairTable from '../components/repairs/RepairTable'
import RepairForm from '../components/repairs/RepairForm'
import RepairDetails from '../components/repairs/RepairDetails'
import { productsApi, repairsApi } from '../services/api'

export default function RepairsPage() {
  // Repair records and product references loaded from the FastAPI backend
  const [repairs, setRepairs] = useState([])
  const [products, setProducts] = useState([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let cancelled = false

    const loadData = async () => {
      setIsLoading(true)
      try {
        const [productList, repairList] = await Promise.all([
          productsApi.list(),
          repairsApi.list(),
        ])
        if (!cancelled) {
          setProducts(productList)
          setRepairs(repairList)
          setError('')
        }
      } catch (err) {
        if (!cancelled) setError(err.message)
      } finally {
        if (!cancelled) setIsLoading(false)
      }
    }

    loadData()
    return () => {
      cancelled = true
    }
  }, [])

  // Map of products by _id for fast normalized lookup
  const productsMap = useMemo(() => {
    const map = {}
    products.forEach((p) => {
      map[p._id] = p
    })
    return map
  }, [products])

  // Search & Filter State
  const [searchTerm, setSearchTerm] = useState('')
  const [outcomeFilter, setOutcomeFilter] = useState('')
  const [categoryFilter, setCategoryFilter] = useState('')
  const [sortOrder, setSortOrder] = useState('date-desc')

  // Modal State
  const [isFormOpen, setIsFormOpen] = useState(false)
  const [isDetailsOpen, setIsDetailsOpen] = useState(false)
  const [selectedRepair, setSelectedRepair] = useState(null)

  // Filtered and sorted repairs
  const filteredRepairs = useMemo(() => {
    const query = searchTerm.trim().toLowerCase()

    return repairs
      .filter((repair) => {
        const product = productsMap[repair.product_id] || {
          brand: '',
          model: '',
          serial_number: '',
          category: '',
        }

        // 1. Search filter: serial_number, brand, model, fault_description
        const matchesSearch =
          query === '' ||
          product.serial_number.toLowerCase().includes(query) ||
          product.brand.toLowerCase().includes(query) ||
          product.model.toLowerCase().includes(query) ||
          repair.fault_description.toLowerCase().includes(query) ||
          repair.service_center.toLowerCase().includes(query)

        // 2. Outcome filter
        const matchesOutcome =
          outcomeFilter === '' || repair.outcome === outcomeFilter

        // 3. Category filter
        const matchesCategory =
          categoryFilter === '' || product.category === categoryFilter

        return matchesSearch && matchesOutcome && matchesCategory
      })
      .sort((a, b) => {
        if (sortOrder === 'date-desc') {
          return new Date(b.repair_date) - new Date(a.repair_date)
        }
        if (sortOrder === 'date-asc') {
          return new Date(a.repair_date) - new Date(b.repair_date)
        }
        if (sortOrder === 'cost-desc') {
          return (Number(b.total_cost) || 0) - (Number(a.total_cost) || 0)
        }
        if (sortOrder === 'cost-asc') {
          return (Number(a.total_cost) || 0) - (Number(b.total_cost) || 0)
        }
        return 0
      })
  }, [repairs, productsMap, searchTerm, outcomeFilter, categoryFilter, sortOrder])

  // Handlers
  const handleOpenAddForm = () => {
    setIsFormOpen(true)
  }

  const handleOpenDetails = (repair) => {
    setSelectedRepair(repair)
    setIsDetailsOpen(true)
  }

  const handleSaveRepair = async (newRepairPayload) => {
    const repairBody = { ...newRepairPayload }
    delete repairBody._id

    try {
      // total_cost is recomputed by the backend from labor + parts
      const created = await repairsApi.create(repairBody)
      setRepairs((prev) => [created, ...prev])
      setError('')
    } catch (err) {
      setError(err.message)
    }
  }

  const handleResetFilters = () => {
    setSearchTerm('')
    setOutcomeFilter('')
    setCategoryFilter('')
    setSortOrder('date-desc')
  }

  return (
    <div className="page-container">
      {/* 1. Page Header */}
      <div className="products-header-group">
        <div>
          <div className="header-badge-row">
            <h2 className="page-header-title">Repair History</h2>
            <span className="demo-data-badge" title="Records loaded from the MongoDB repair_events collection">
              LIVE DATA
            </span>
          </div>
          <p className="page-header-subtitle">
            Record, monitor and analyze electronic product repair activities.
          </p>
        </div>

        <button
          type="button"
          className="btn-add-product"
          onClick={handleOpenAddForm}
          title="Record a new servicing ticket"
        >
          <Wrench size={18} strokeWidth={2.2} />
          <span>Record New Repair</span>
        </button>
      </div>

      {/* Backend Error Banner */}
      {error && (
        <div className="demo-notice-banner" role="alert">
          <Info className="demo-notice-icon" size={18} aria-hidden="true" />
          <p className="demo-notice-text">
            <strong>API error:</strong> {error}
          </p>
        </div>
      )}

      {/* Data Source Notice Banner */}
      <div className="demo-notice-banner">
        <Info className="demo-notice-icon" size={18} aria-hidden="true" />
        <p className="demo-notice-text">
          <strong>Repair Events Collection:</strong> Service tickets are linked to their product via the <code>product_id</code> reference and persisted through the FastAPI <code>/api/repairs</code> endpoints.
        </p>
      </div>

      {/* 2. Dynamically Calculated Summary Cards */}
      <RepairStats repairs={repairs} />

      {/* 3. Search and Filtering Controls */}
      <RepairFilters
        searchTerm={searchTerm}
        onSearchChange={setSearchTerm}
        outcomeFilter={outcomeFilter}
        onOutcomeChange={setOutcomeFilter}
        categoryFilter={categoryFilter}
        onCategoryChange={setCategoryFilter}
        sortOrder={sortOrder}
        onSortChange={setSortOrder}
        onResetFilters={handleResetFilters}
        totalCount={repairs.length}
        filteredCount={filteredRepairs.length}
      />

      {/* 4. Repair Records Table */}
      {isLoading ? (
        <div className="table-card empty-state-card">
          <div className="empty-state-content">
            <p className="empty-state-desc">Loading repair events from MongoDB…</p>
          </div>
        </div>
      ) : (
        <RepairTable
          repairs={filteredRepairs}
          productsMap={productsMap}
          onViewDetails={handleOpenDetails}
          onResetFilters={handleResetFilters}
        />
      )}

      {/* 5. Record New Repair Form Modal */}
      {isFormOpen && (
        <RepairForm
          key="new-repair-modal"
          isOpen={isFormOpen}
          onClose={() => setIsFormOpen(false)}
          onSubmit={handleSaveRepair}
          products={products}
        />
      )}

      {/* 6. Repair Details Modal */}
      <RepairDetails
        isOpen={isDetailsOpen}
        onClose={() => setIsDetailsOpen(false)}
        repair={selectedRepair}
        product={selectedRepair ? productsMap[selectedRepair.product_id] : null}
      />
    </div>
  )
}
