"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth";
import { api, Product, Kpi, Forecast, Explanation, GlobalExplanation } from "@/lib/api";
import Navbar from "@/components/Navbar";
import KpiCard from "@/components/KpiCard";
import ProductSelector from "@/components/ProductSelector";
import ForecastChart from "@/components/ForecastChart";
import ShapWaterfall from "@/components/ShapWaterfall";
import GlobalImportanceChart from "@/components/GlobalImportanceChart";

export default function DashboardPage() {
  const { isAuthenticated, loading: authLoading } = useAuth();
  const router = useRouter();

  const [products, setProducts] = useState<Product[]>([]);
  const [kpi, setKpi] = useState<Kpi | null>(null);
  const [globalExplanation, setGlobalExplanation] = useState<GlobalExplanation | null>(null);
  const [selectedSku, setSelectedSku] = useState<string>("");
  const [selectedStore, setSelectedStore] = useState<string>("");
  const [forecast, setForecast] = useState<Forecast | null>(null);
  const [explanation, setExplanation] = useState<Explanation | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loadingDetail, setLoadingDetail] = useState(false);

  useEffect(() => {
    if (authLoading) return;
    if (!isAuthenticated) {
      router.replace("/login");
      return;
    }

    (async () => {
      try {
        const [productList, kpis, globalExp] = await Promise.all([
          api.products(),
          api.kpis(),
          api.explainGlobal(),
        ]);
        setProducts(productList);
        setKpi(kpis);
        setGlobalExplanation(globalExp);
        if (productList.length > 0) {
          setSelectedSku(productList[0].sku);
          setSelectedStore(productList[0].store);
        }
      } catch (err) {
        setError("Could not load data from the API. Make sure the backend is running on the configured URL.");
      }
    })();
  }, [authLoading, isAuthenticated, router]);

  useEffect(() => {
    if (!selectedSku || !selectedStore) return;
    setLoadingDetail(true);
    setError(null);

    Promise.all([api.forecast(selectedSku, selectedStore), api.explain(selectedSku, selectedStore)])
      .then(([f, e]) => {
        setForecast(f);
        setExplanation(e);
      })
      .catch(() => setError("Could not load forecast/explanation for this product."))
      .finally(() => setLoadingDetail(false));
  }, [selectedSku, selectedStore]);

  if (authLoading || !isAuthenticated) {
    return <div className="flex min-h-screen items-center justify-center text-slate-500">Loading...</div>;
  }

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />

      <main className="mx-auto max-w-6xl space-y-6 px-6 py-8">
        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">{error}</div>
        )}

        {kpi && (
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
            <KpiCard label="RMSE" value={kpi.rmse.toFixed(2)} sublabel="units, held-out test set" />
            <KpiCard label="MAE" value={kpi.mae.toFixed(2)} sublabel="units, held-out test set" />
            <KpiCard label="Model" value={kpi.model_backend} sublabel={`${kpi.n_train.toLocaleString()} training rows`} />
            <KpiCard
              label="Explainer"
              value={kpi.explainer_backend}
              sublabel={`${kpi.sku_count} SKUs · ${kpi.store_count} stores`}
              accent={kpi.explainer_backend === "shap" ? "good" : "warn"}
            />
          </div>
        )}

        {products.length > 0 && (
          <ProductSelector
            products={products}
            selectedSku={selectedSku}
            selectedStore={selectedStore}
            onChange={(sku, store) => {
              setSelectedSku(sku);
              setSelectedStore(store);
            }}
          />
        )}

        {loadingDetail && <div className="text-sm text-slate-400">Loading forecast and explanation...</div>}

        {forecast && !loadingDetail && (
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
            <div className="lg:col-span-2">
              <ForecastChart history={forecast.history} />
            </div>
            <div className="space-y-4">
              <KpiCard
                label="Recommended reorder point"
                value={`${forecast.reorder_point} units`}
                sublabel="7-day lead time, ~95% service level"
              />
              <KpiCard label="Safety stock" value={`${forecast.safety_stock} units`} sublabel="buffer against demand variability" />
            </div>
          </div>
        )}

        {explanation && !loadingDetail && (
          <ShapWaterfall
            contributions={explanation.contributions}
            predictedUnits={explanation.predicted_units}
            baseValue={explanation.base_value}
          />
        )}

        {globalExplanation && <GlobalImportanceChart importances={globalExplanation.importances} />}
      </main>
    </div>
  );
}
