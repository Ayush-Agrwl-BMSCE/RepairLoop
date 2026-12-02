import { useState, useMemo, useEffect } from 'react'
import { Plus, Info } from 'lucide-react'
import ProductStats from '../components/products/ProductStats'
import ProductFilters from '../components/products/ProductFilters'
import ProductTable from '../components/products/ProductTable'
import ProductForm from '../components/products/ProductForm'
import ProductDetails from '../components/products/ProductDetails'
import { productsApi } from '../services/api'

export default function ProductsPage() {
  // Products loaded from MongoDB through the FastAPI backend
  const [products, setProducts] = useState([])
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState('')

  // Shared data context holding products registry
  const { products, addProduct, updateProduct, deleteProduct } = useData()

  // Search & Filter State (synced with URL search param)
  const urlSearch = searchParams.get('search') || ''
  const [prevUrlSearch, setPrevUrlSearch] = useState(urlSearch)
  const [searchTerm, setSearchTerm] = useState(urlSearch)
  const [categoryFilter, setCategoryFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [sortOrder, setSortOrder] = useState('date-desc')

  // Adjust state during render when URL query param changes
  if (urlSearch !== prevUrlSearch) {
    setPrevUrlSearch(urlSearch)
    setSearchTerm(urlSearch)
  }

  // Modal State
  const [isFormOpen, setIsFormOpen] = useState(false)
  const [editingProduct, setEditingProduct] = useState(null)
  const [isDetailsOpen, setIsDetailsOpen] = useState(false)
  const [selectedProduct, setSelectedProduct] = useState(null)

  useEffect(() => {
    let cancelled = false

    const loadProducts = async () => {
      setIsLoading(true)
      try {
        const records = await productsApi.list()
        if (!cancelled) {
          setProducts(records)
          setError('')
        }
      } catch (err) {
        if (!cancelled) setError(err.message)
      } finally {
        if (!cancelled) setIsLoading(false)
      }
    }

    loadProducts()
    return () => {
      cancelled = true
    }
  }, [])

  // Filtered products list based on search term, category, and status
  const filteredProducts = useMemo(() => {
    return products
      .filter((product) => {
        // 1. Search filter: serial_number, brand, model
        const query = searchTerm.trim().toLowerCase()
        const matchesSearch =
          query === '' ||
          product.serial_number.toLowerCase().includes(query) ||
          product.brand.toLowerCase().includes(query) ||
          product.model.toLowerCase().includes(query)

        // 2. Category filter
        const matchesCategory = categoryFilter === '' || product.category === categoryFilter

        // 3. Status filter
        const matchesStatus = statusFilter === '' || product.current_status === statusFilter

        return matchesSearch && matchesCategory && matchesStatus
      })
      .sort((a, b) => {
        if (sortOrder === 'date-desc') {
          return new Date(b.purchase_date) - new Date(a.purchase_date)
        }
        if (sortOrder === 'date-asc') {
          return new Date(a.purchase_date) - new Date(b.purchase_date)
        }
        if (sortOrder === 'brand-asc') {
          return `${a.brand} ${a.model}`.localeCompare(`${b.brand} ${b.model}`)
        }
        if (sortOrder === 'serial-asc') {
          return a.serial_number.localeCompare(b.serial_number)
        }
        return 0
      })
  }, [products, searchTerm, categoryFilter, statusFilter, sortOrder])

  // Existing serial numbers for validation
  const existingSerials = useMemo(() => {
    return products.map((p) => p.serial_number)
  }, [products])

  // Handlers for Add, Edit, and Delete
  const handleOpenAddForm = () => {
    setEditingProduct(null)
    setIsFormOpen(true)
  }

  const handleOpenEditForm = (product) => {
    setEditingProduct(product)
    setIsFormOpen(true)
  }

  const handleOpenDetails = (product) => {
    setSelectedProduct(product)
    setIsDetailsOpen(true)
  }

  const handleSaveProduct = async (productPayload) => {
    const productBody = { ...productPayload }
    delete productBody._id
    delete productBody.created_at

    try {
      if (editingProduct) {
        // Update existing product in MongoDB
        const updated = await productsApi.update(editingProduct._id, productBody)
        setProducts((prev) =>
          prev.map((item) => (item._id === updated._id ? updated : item))
        )
      } else {
        // Register a new product document
        const created = await productsApi.create(productBody)
        setProducts((prev) => [created, ...prev])
      }
      setError('')
    } catch (err) {
      setError(err.message)
    }
  }

  const handleResetFilters = () => {
    setSearchTerm('')
    setCategoryFilter('')
    setStatusFilter('')
    setSortOrder('date-desc')
    setSearchParams({})
  }

  return (
    <div className="page-container">
      {/* 1. Header with Add Product Button & DEMO DATA Indicator */}
      <div className="products-header-group">
        <div className="page-header">
          <div className="page-header-title-row">
            <h2 className="page-header-title">Product Management</h2>
            <span className="demo-data-badge" title="Records loaded from the MongoDB products collection">
              <span className="demo-data-dot" aria-hidden="true" />
              LIVE DATA
            </span>
          </div>
          <p className="page-header-subtitle">
            Register, monitor and manage electronic products throughout their lifecycle.
          </p>
        </div>

        <button
          type="button"
          className="btn-add-product"
          onClick={handleOpenAddForm}
          title="Register a new electronic device"
        >
          <Plus size={18} strokeWidth={2.4} />
          <span>Add Product</span>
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
          <strong>Products Collection:</strong> Records are read from and written to MongoDB through the FastAPI <code>/api/products</code> endpoints.
        </p>
      </div>

      {/* 2. Compact Summary Cards (dynamically computed from state) */}
      <ProductStats products={products} />

      {/* 3. Search and Filtering Controls */}
      <ProductFilters
        searchTerm={searchTerm}
        onSearchChange={setSearchTerm}
        categoryFilter={categoryFilter}
        onCategoryChange={setCategoryFilter}
        statusFilter={statusFilter}
        onStatusChange={setStatusFilter}
        sortOrder={sortOrder}
        onSortChange={setSortOrder}
        onResetFilters={handleResetFilters}
        totalCount={products.length}
        filteredCount={filteredProducts.length}
      />

      {/* 4. Product Listing Table */}
      {isLoading ? (
        <div className="table-card empty-state-card">
          <div className="empty-state-content">
            <p className="empty-state-desc">Loading products from MongoDB…</p>
          </div>
        </div>
      ) : (
        <ProductTable
          products={filteredProducts}
          onViewDetails={handleOpenDetails}
          onEdit={handleOpenEditForm}
          onResetFilters={handleResetFilters}
        />
      )}

      {/* 5. Add / Edit Product Form Modal */}
      {isFormOpen && (
        <ProductForm
          key={editingProduct ? editingProduct.serial_number : 'new'}
          isOpen={isFormOpen}
          onClose={() => setIsFormOpen(false)}
          onSubmit={handleSaveProduct}
          initialData={editingProduct}
          existingSerials={existingSerials}
        />
      )}

      {/* 6. Product Details Modal */}
      <ProductDetails
        isOpen={isDetailsOpen}
        onClose={() => setIsDetailsOpen(false)}
        product={selectedProduct}
        onEdit={handleOpenEditForm}
      />
    </div>
  )
}
