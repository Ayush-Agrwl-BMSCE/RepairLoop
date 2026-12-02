import { useState, useMemo, useEffect } from 'react'
import { Info } from 'lucide-react'
import AnalyticsStats from '../components/analytics/AnalyticsStats'
import AnalyticsFilters from '../components/analytics/AnalyticsFilters'
import ProductStatusChart from '../components/analytics/ProductStatusChart'
import RepairTrendsChart from '../components/analytics/RepairTrendsChart'
import ComponentReplacementChart from '../components/analytics/ComponentReplacementChart'
import RepairExpenditureChart from '../components/analytics/RepairExpenditureChart'
import LifecycleEventsChart from '../components/analytics/LifecycleEventsChart'
import ProductCategoryChart from '../components/analytics/ProductCategoryChart'
import AggregationConcepts from '../components/analytics/AggregationConcepts'
import { analyticsApi } from '../services/api'

const EMPTY_KPIS = {
  totalProducts: 0,
  totalRepairs: 0,
  totalLifecycleEvents: 0,
  totalExpenditure: 0,
}

const EMPTY_ANALYTICS = {
  kpis: EMPTY_KPIS,
  productStatusData: [],
  repairTrendsData: [],
  componentReplacementData: [],
  expenditureByCategoryData: [],
  lifecycleDistributionData: [],
  productCategoryData: [],
}

export default function AnalyticsPage() {
  // Filter State
  const [categoryFilter, setCategoryFilter] = useState('')
  const [dateRangeFilter, setDateRangeFilter] = useState('all')

  // Aggregated results computed by MongoDB on the backend
  const [analytics, setAnalytics] = useState(EMPTY_ANALYTICS)
  const [isLoading, setIsLoading] = useState(true)
  const [error, setError] = useState('')

  // Query parameters forwarded to every analytics endpoint
  const filters = useMemo(() => {
    const query = {}
    if (categoryFilter) query.category = categoryFilter
    if (dateRangeFilter === '2024' || dateRangeFilter === '2023') {
      query.year = Number(dateRangeFilter)
    }
    if (dateRangeFilter === '6m') {
      const since = new Date()
      since.setMonth(since.getMonth() - 6)
      query.since = since.toISOString().slice(0, 10)
    }
    return query
  }, [categoryFilter, dateRangeFilter])

  useEffect(() => {
    let cancelled = false

    const loadAnalytics = async () => {
      setIsLoading(true)
      try {
        const [kpis, statuses, trends, components, expenditure, lifecycle, categories] =
          await Promise.all([
            analyticsApi.summary(filters),
            analyticsApi.statusDistribution({ category: filters.category }),
            analyticsApi.repairTrends(filters),
            analyticsApi.commonFaultyParts(filters),
            analyticsApi.repairCostByCategory(filters),
            analyticsApi.lifecycleDistribution(filters),
            analyticsApi.categoryDistribution(filters),
          ])

        if (cancelled) return

        setAnalytics({
          kpis,
          productStatusData: statuses,
          repairTrendsData: trends,
          componentReplacementData: components,
          expenditureByCategoryData: expenditure,
          lifecycleDistributionData: lifecycle,
          productCategoryData: categories,
        })
        setError('')
      } catch (err) {
        if (!cancelled) setError(err.message)
      } finally {
        if (!cancelled) setIsLoading(false)
      }
    }

    loadAnalytics()
    return () => {
      cancelled = true
    }
  }, [filters])

  const {
    kpis,
    productStatusData,
    repairTrendsData,
    componentReplacementData,
    expenditureByCategoryData,
    lifecycleDistributionData,
    productCategoryData,
  } = analytics

  const handleResetFilters = () => {
    setCategoryFilter('')
    setDateRangeFilter('all')
  }

  return (
    <div className="page-container">
      {/* 1. Page Header */}
      <div className="products-header-group">
        <div>
          <div className="header-badge-row">
            <h2 className="page-header-title">Analytics &amp; Insights</h2>
            <span
              className="demo-data-badge"
              title="Charts are computed by MongoDB aggregation pipelines"
            >
              LIVE DATA
            </span>
          </div>
          <p className="page-header-subtitle">
            Explore product inventory, repair performance, component replacement patterns and lifecycle activities.
          </p>
        </div>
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

      {/* Aggregation Notice Banner */}
      <div className="demo-notice-banner">
        <Info className="demo-notice-icon" size={18} aria-hidden="true" />
        <p className="demo-notice-text">
          <strong>Database Analytics:</strong> Every chart below is produced by a MongoDB aggregation pipeline ($match, $lookup, $unwind, $group, $sort) executed by the FastAPI <code>/api/analytics/*</code> endpoints.
          {isLoading && ' Running aggregation pipelines…'}
        </p>
      </div>

      {/* 2. Interactive Analytical Filter Bar */}
      <AnalyticsFilters
        categoryFilter={categoryFilter}
        onCategoryChange={setCategoryFilter}
        dateRangeFilter={dateRangeFilter}
        onDateRangeChange={setDateRangeFilter}
        onResetFilters={handleResetFilters}
        productsCount={kpis.totalProducts}
        repairsCount={kpis.totalRepairs}
        eventsCount={kpis.totalLifecycleEvents}
      />

      {/* 3. Summary KPI Cards */}
      <AnalyticsStats
        totalProducts={kpis.totalProducts}
        totalRepairs={kpis.totalRepairs}
        totalLifecycleEvents={kpis.totalLifecycleEvents}
        totalExpenditure={kpis.totalExpenditure}
      />

      {/* 4. Chart Grid Row 1: Inventory Status & Repair Activity Trends */}
      <div className="charts-grid-two">
        <ProductStatusChart data={productStatusData} />
        <RepairTrendsChart data={repairTrendsData} />
      </div>

      {/* 5. Chart Grid Row 2: Frequently Replaced Parts & Repair Expenditure by Category */}
      <div className="charts-grid-two">
        <ComponentReplacementChart data={componentReplacementData} />
        <RepairExpenditureChart data={expenditureByCategoryData} />
      </div>

      {/* 6. Chart Grid Row 3: Lifecycle Milestone Distribution & Asset Volume by Category */}
      <div className="charts-grid-two">
        <LifecycleEventsChart data={lifecycleDistributionData} />
        <ProductCategoryChart data={productCategoryData} />
      </div>

      {/* 7. MongoDB Big Data Analytics Educational Mapping */}
      <AggregationConcepts />
    </div>
  )
}
