import { Product } from "@/lib/api";

interface ProductSelectorProps {
  products: Product[];
  selectedSku: string;
  selectedStore: string;
  onChange: (sku: string, store: string) => void;
}

export default function ProductSelector({ products, selectedSku, selectedStore, onChange }: ProductSelectorProps) {
  const skus = Array.from(new Set(products.map((p) => p.sku))).sort();
  const storesForSku = products.filter((p) => p.sku === selectedSku).map((p) => p.store);
  const currentProduct = products.find((p) => p.sku === selectedSku);

  return (
    <div className="flex flex-wrap items-end gap-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div>
        <label className="mb-1 block text-xs font-medium uppercase tracking-wide text-slate-500">Product</label>
        <select
          className="min-w-[220px] rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none"
          value={selectedSku}
          onChange={(e) => {
            const newSku = e.target.value;
            const firstStore = products.find((p) => p.sku === newSku)?.store ?? "";
            onChange(newSku, firstStore);
          }}
        >
          {skus.map((sku) => {
            const p = products.find((prod) => prod.sku === sku);
            return (
              <option key={sku} value={sku}>
                {p?.product_name} ({sku})
              </option>
            );
          })}
        </select>
      </div>

      <div>
        <label className="mb-1 block text-xs font-medium uppercase tracking-wide text-slate-500">Store</label>
        <select
          className="min-w-[160px] rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none"
          value={selectedStore}
          onChange={(e) => onChange(selectedSku, e.target.value)}
        >
          {storesForSku.map((store) => (
            <option key={store} value={store}>
              {store}
            </option>
          ))}
        </select>
      </div>

      {currentProduct && (
        <div className="ml-auto rounded-lg bg-slate-50 px-3 py-2 text-xs text-slate-500">
          Category: <span className="font-medium text-slate-700">{currentProduct.category}</span> · Region:{" "}
          <span className="font-medium text-slate-700">{currentProduct.region}</span>
        </div>
      )}
    </div>
  );
}
